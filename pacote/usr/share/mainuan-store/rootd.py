"""Sessões de administrador da Mainuan Store.

`session` (helper.py): tarefas de fundo sem palavra-passe para administradores (regra polkit): listas do
APT, repositório mais rápido, pasta /appimage, firmware e fontes. Não instala nem remove nada.

`auth` (helper-auth.py): instalar, remover e atualizar (APT, Flatpak, DEB). Não está na regra polkit,
por isso o pkexec pede a palavra-passe de administrador. A sessão abre-se no primeiro comando de um
lote e fecha-se pouco depois de o lote terminar: várias apps escolhidas de uma vez = uma palavra-passe.

Cada sessão é um `pkexec <helper> serve` que recebe pedidos em JSON pelo stdin; cada pedido corre o
helper com os mesmos argumentos (e as mesmas verificações) de sempre.
"""
import io
import json
import os
import subprocess
import threading

HELPER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper.py")
HELPER_AUTH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper-auth.py")


class RootProc:
    """Objeto parecido com subprocess.Popen para um pedido enviado à sessão."""

    def __init__(self, session, rid, rc=None):
        r, w = os.pipe()
        self.stdout = io.BufferedReader(io.FileIO(r, "rb"), 4096)
        self._w = w
        self._session = session
        self._rid = rid
        self._ev = threading.Event()
        self.returncode = None
        if rc is not None:
            self.finish(rc)

    def feed(self, text):
        try:
            os.write(self._w, text.encode("utf-8", "replace"))
        except OSError:
            pass

    def finish(self, rc):
        if self.returncode is None:
            self.returncode = rc
            try:
                os.close(self._w)
            except OSError:
                pass
            self._ev.set()

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self._ev.wait(timeout)
        return self.returncode

    def terminate(self):
        self._session.cancel(self._rid)

    kill = terminate


class Session:
    program = HELPER

    def __init__(self):
        self._proc = None
        self._lock = threading.Lock()          # só um pedido de palavra-passe de cada vez
        self._wlock = threading.Lock()
        self._pending = {}
        self._next = 0
        self._ready = threading.Event()
        self.last_rc = 0

    # ----- estado -----
    def alive(self):
        return self._proc is not None and self._proc.poll() is None and self._ready.is_set()

    def ensure(self):
        """Garante a sessão (abre o pedido de palavra-passe se for preciso). False se cancelada."""
        with self._lock:
            if self.alive():
                return True
            if not self._allow():
                self.last_rc = 126
                return False
            self._ready.clear()
            try:
                proc = subprocess.Popen(["pkexec", self.program, "serve"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            except OSError:
                self.last_rc = 127
                return False
            self._proc = proc
            threading.Thread(target=self._reader, args=(proc,), daemon=True).start()
            # variável local: o leitor pode pôr self._proc a None se o pedido for cancelado
            while not self._ready.wait(0.2):
                if proc.poll() is not None:
                    break
            if not self._ready.is_set():
                self.last_rc = proc.wait() or 126
                if self._proc is proc:
                    self._proc = None
                self._failed()
                return False
            return True

    def _allow(self):
        return True

    def _failed(self):
        pass

    def stop(self):
        p, self._proc = self._proc, None
        if p is not None:
            try:
                p.stdin.close()
            except OSError:
                pass

    # ----- pedidos -----
    def _send(self, obj):
        with self._wlock:
            self._proc.stdin.write((json.dumps(obj) + "\n").encode("utf-8"))
            self._proc.stdin.flush()

    def popen(self, args):
        if not self.ensure():
            return RootProc(self, -1, self.last_rc if self.last_rc in (126, 127) else 126)
        self._next += 1
        rid = self._next
        rp = RootProc(self, rid)
        self._pending[rid] = rp
        try:
            self._send({"id": rid, "args": list(args)})
        except (OSError, ValueError, AttributeError):
            self._pending.pop(rid, None)
            rp.finish(126)
        return rp

    def cancel(self, rid):
        try:
            self._send({"id": rid, "cancel": True})
        except (OSError, ValueError, AttributeError):
            pass

    def run(self, args, timeout=None):
        """(rc, texto) de um pedido completo."""
        p = self.popen(args)
        chunks = []
        while True:
            data = p.stdout.read1(4096)
            if not data:
                break
            chunks.append(data)
        p.wait(timeout)
        return p.returncode if p.returncode is not None else 1, b"".join(chunks).decode("utf-8", "replace")

    # ----- leitura das respostas -----
    def _reader(self, proc):
        try:
            for raw in proc.stdout:
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                if msg.get("ready"):
                    self._ready.set()
                    continue
                rp = self._pending.get(msg.get("id"))
                if rp is None:
                    continue
                if "o" in msg:
                    rp.feed(msg["o"])
                if "rc" in msg:
                    self._pending.pop(msg["id"], None)
                    rp.finish(int(msg["rc"]))
        finally:
            rc = proc.wait()
            if self._proc is proc:
                self._proc = None
            self._ready.clear()
            for rid, rp in list(self._pending.items()):
                rp.finish(rc if rc else 1)
            self._pending.clear()


class AuthSession(Session):
    """Sessão que pede a palavra-passe, uma vez por lote de operações.

    begin()/end() delimitam cada operação (instalar, remover, atualizar). A palavra-passe só é pedida
    quando a operação precisa mesmo de administrador (primeiro comando enviado). Enquanto houver
    operações em curso - ou nos GRACE segundos depois da última, para apanhar as apps escolhidas de
    seguida - a sessão continua aberta; depois fecha-se e o lote seguinte volta a pedir a palavra-passe.
    Se o utilizador cancelar o pedido, as restantes operações do mesmo lote não voltam a perguntar."""
    program = HELPER_AUTH
    GRACE = 6.0

    def __init__(self):
        super().__init__()
        self._count = 0
        self._clock = threading.Lock()
        self._timer = None
        self._declined = False

    def begin(self):
        with self._clock:
            self._count += 1
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None

    def end(self):
        with self._clock:
            self._count = max(0, self._count - 1)
            if self._count == 0:
                if self._timer is not None:
                    self._timer.cancel()
                self._timer = threading.Timer(self.GRACE, self._close_batch)
                self._timer.daemon = True
                self._timer.start()

    def _close_batch(self):
        with self._clock:
            if self._count:
                return
            self._timer = None
            self._declined = False
        self.stop()

    def _allow(self):
        return not self._declined          # cancelou o pedido: não pergunta outra vez neste lote

    def _failed(self):
        if self.last_rc in (126, 127):
            self._declined = True

    def stop(self):
        with self._clock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None
        super().stop()


session = Session()
auth = AuthSession()
