#!/usr/bin/python3
"""Programa auxiliar da Mainuan Store (corre como root via pkexec).

Modos:
  helper.py apt <ficheiro-cancelar> <argumentos apt-get>      (instalar/remover/atualizar com cancelamento)
  helper.py flatpak <ficheiro-cancelar> <argumentos flatpak>  (instalação system-wide com palavra-passe)
  helper.py <ficheiro> <índice> <yes|no>                      (ativar/desativar fonte APT)

  helper.py fwupd <enable-remote|disable-remote> <id>
  helper.py serve                                  (sessão: recebe pedidos em JSON no stdin; um só pedido de palavra-passe)
  helper.py mirror auto                            (escolhe o repositório Ubuntu mais rápido, com cópia de segurança)
  helper.py selfupdate <ficheiro-cancelar> <ficheiro.deb> [sha256]  (atualiza a própria loja: dpkg -i + apt-get install -f)
  helper.py appimage put <origem> <nome.AppImage> [replace]  (copia para /appimage, protegido)
  helper.py appimage rm <nome.AppImage>                       (remove de /appimage)
  helper.py appimage sync                                     (reaplica a proteção)

Instalar, remover e atualizar (apt install/remove/upgrade, flatpak install/uninstall/update, selfupdate)
só são aceites quando o helper é iniciado por helper-auth.py: esse programa não está na regra polkit da
loja, por isso o pkexec pede sempre a palavra-passe de administrador. Pelo helper.py (sem palavra-passe
para administradores) ficam só as tarefas de fundo: apt update, flatpak update --appstream, espelho,
/appimage, firmware e fontes APT.

Só aceita argumentos de uma lista restrita; recusa tudo o resto."""
import fcntl
import hashlib
import json
import os
import pwd
import re
import pty
import shutil
import signal
import subprocess
import sys
import struct
import tempfile
import termios
import threading
import time
import urllib.request

ENTRY = os.path.realpath(sys.argv[0]) if sys.argv and sys.argv[0] else os.path.realpath(__file__)
AUTH = os.path.basename(ENTRY) == "helper-auth.py"     # iniciado com palavra-passe (instalar/remover/atualizar)
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9+._:~-]*$")
APT_SUB = {"install", "remove", "update", "upgrade"}
APT_FLAGS = {"-y", "--only-upgrade"}
APT_OPT_VALUES = {"APT::Status-Fd=1", "Dpkg::Use-Pty=0", "Acquire::Languages=none", "Acquire::Retries=2"}
FLATPAK_SUB = {"install", "uninstall", "update"}
FLATPAK_FLAGS = {"--system", "-y", "--noninteractive", "--appstream"}


def toggle_sources(text, idx, flag):
    stanzas = re.split(r"\n\s*\n", text.strip("\n"))
    lines = [l for l in stanzas[idx].split("\n") if not l.lower().startswith("enabled:")]
    lines.append("Enabled: " + flag)
    stanzas[idx] = "\n".join(lines)
    return "\n\n".join(stanzas) + "\n"


def toggle_list(text, idx, flag):
    lines = text.split("\n")
    m = re.match(r"^(\s*)(#\s*)?(deb\s+.*)$", lines[idx])
    if not m:
        raise ValueError("linha inválida")
    lines[idx] = m.group(1) + ("" if flag == "yes" else "# ") + m.group(3)
    return "\n".join(lines)


def valid_apt(args):
    i = 0
    while i < len(args) and args[i] == "-o":
        if i + 1 >= len(args) or args[i + 1] not in APT_OPT_VALUES:
            return False
        i += 2
    if i >= len(args) or args[i] not in APT_SUB:
        return False
    if not AUTH and args[i] != "update":
        return False             # instalar/remover/atualizar pacotes exige palavra-passe (helper-auth.py)
    for a in args[i + 1:]:
        if a in APT_FLAGS or NAME_RE.match(a):
            continue
        if a.startswith("/") and a.endswith(".deb") and "\0" not in a and os.path.isfile(a):
            continue
        return False
    return True


def valid_flatpak(args):
    if not args or args[0] not in FLATPAK_SUB:
        return False
    if not AUTH and not (args[0] == "update" and "--appstream" in args):
        return False             # só metadados sem palavra-passe
    return all(a in FLATPAK_FLAGS or NAME_RE.match(a) for a in args[1:])


def valid_cancel(path):
    return (os.path.basename(path).startswith("cancel-")
            and os.path.dirname(path).endswith("/.cache/mainuan-store")
            and not os.path.islink(path))


def run_guarded(prog, args, cancel, use_pty=False):
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "DEBIAN_FRONTEND": "noninteractive",
           "HOME": "/root", "LANG": "C.UTF-8"}
    master = pump = None
    if use_pty:
        # terminal virtual: o flatpak só mostra a percentagem do progresso quando a saída é um terminal
        master, slave = pty.openpty()
        try:
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 110, 0, 0))
        except OSError:
            pass
        env["TERM"] = "xterm"
        p = subprocess.Popen([prog] + args, env=env, stdin=subprocess.DEVNULL, stdout=slave, stderr=slave,
                             close_fds=True)
        os.close(slave)

        def forward():
            while True:
                try:
                    data = os.read(master, 4096)
                except OSError:
                    break
                if not data:
                    break
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
        pump = threading.Thread(target=forward, daemon=True)
        pump.start()
    else:
        p = subprocess.Popen([prog] + args, env=env)
    try:
        while True:
            try:
                return p.wait(timeout=0.3)
            except subprocess.TimeoutExpired:
                pass
            if os.path.exists(cancel):
                p.send_signal(signal.SIGINT)
                try:
                    p.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    p.terminate()
                    p.wait(timeout=10)
                return 130
    finally:
        if pump is not None:
            pump.join(2)
            try:
                os.close(master)
            except OSError:
                pass


def toggle_main(argv):
    if len(argv) != 3:
        return 2
    path, flag = argv[0], argv[2]
    real = os.path.realpath(path)
    allowed = real == "/etc/apt/sources.list" or (
        real.startswith("/etc/apt/sources.list.d/") and real.endswith((".list", ".sources")))
    if not allowed or flag not in ("yes", "no"):
        return 2
    try:
        idx = int(argv[1])
        with open(real, encoding="utf-8") as f:
            text = f.read()
        new = toggle_sources(text, idx, flag) if real.endswith(".sources") else toggle_list(text, idx, flag)
        tmp = real + ".mainuan-tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(new)
        os.chmod(tmp, 0o644)
        os.replace(tmp, real)
    except Exception as exc:  # noqa: BLE001
        print(exc, file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------- sessão de administrador
def serve():
    """Sessão única: a loja abre este processo uma só vez (pkexec, uma palavra-passe) e envia pedidos
    em JSON pelo stdin. Cada pedido corre este mesmo helper com os mesmos argumentos que teria na
    linha de comandos, por isso a lista de comandos permitidos é exatamente a de sempre. Termina quando
    a loja fecha (stdin fechado). Sem socket: só quem tem o pipe (a janela da loja) fala com ele."""
    out_lock = threading.Lock()
    children = {}

    def send(obj):
        with out_lock:
            sys.stdout.write(json.dumps(obj) + "\n")
            sys.stdout.flush()

    def worker(rid, args):
        rc = 1
        try:
            p = subprocess.Popen([sys.executable, ENTRY] + args,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            children[rid] = p
            while True:
                chunk = p.stdout.read1(4096)
                if not chunk:
                    break
                send({"id": rid, "o": chunk.decode("utf-8", "replace")})
            rc = p.wait()
        except Exception as exc:  # noqa: BLE001
            send({"id": rid, "o": str(exc) + "\n"})
        finally:
            children.pop(rid, None)
        send({"id": rid, "rc": rc})

    send({"ready": True})
    for line in sys.stdin:
        try:
            req = json.loads(line)
        except ValueError:
            continue
        if not isinstance(req, dict):
            continue
        rid = req.get("id")
        if req.get("cancel"):
            p = children.get(rid)
            if p is not None:
                p.terminate()
            continue
        args = req.get("args")
        if (not isinstance(rid, int) or not isinstance(args, list) or not args or len(args) > 80
                or not all(isinstance(a, str) and "\0" not in a for a in args) or args[0] == "serve"):
            send({"id": rid, "rc": 2})
            continue
        threading.Thread(target=worker, args=(rid, args), daemon=True).start()
    for p in list(children.values()):
        p.terminate()
    return 0


# ---------------------------------------------------------------- repositório mais rápido
SRC_FILES = ("/etc/apt/sources.list.d/ubuntu.sources", "/etc/apt/sources.list")
MIRROR_STAMP = "/var/lib/mainuan-store/mirror-checked"
BACKUP_DIR = "/var/backups/mainuan-store"
MIRROR_RE = re.compile(r"https?://(?:[a-z]{2}\.)?archive\.ubuntu\.com/ubuntu/?")


def _codename():
    try:
        with open("/etc/os-release", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VERSION_CODENAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return ""


def _timed_get(base, codename):
    """Segundos para obter o InRelease do espelho (None se falhar)."""
    url = base.rstrip("/") + "/dists/%s/InRelease" % codename
    best = None
    for _ in range(2):
        t0 = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "MainuanStore"}), timeout=8) as r:
                if r.status != 200 or len(r.read(1 << 20)) < 100:
                    return None
        except Exception:  # noqa: BLE001
            return None
        dt = time.time() - t0
        best = dt if best is None else min(best, dt)
    return best


def fast_mirror(argv):
    """Troca o repositório principal do Ubuntu pelo mais rápido (só espelhos oficiais), no máximo
    uma vez por semana, com cópia de segurança e reposição automática se o `apt update` falhar."""
    if argv not in (["auto"], ["force"]):
        return 2
    try:
        if argv == ["auto"] and time.time() - os.path.getmtime(MIRROR_STAMP) < 7 * 86400:
            return 0
    except OSError:
        pass
    code = _codename()
    files = [f for f in SRC_FILES if os.path.isfile(f)]
    if not code or not files:
        return 0
    texts = {}
    for f in files:
        with open(f, encoding="utf-8") as fh:
            texts[f] = fh.read()
    current = None
    for t in texts.values():
        m = MIRROR_RE.search(t)
        if m:
            current = m.group(0).rstrip("/") + "/"
            break
    if not current:
        return 0                                    # outra distribuição/repositório próprio: não mexe
    cands = []
    try:
        req = urllib.request.Request("https://mirrors.ubuntu.com/mirrors.txt", headers={"User-Agent": "MainuanStore"})
        with urllib.request.urlopen(req, timeout=8) as r:
            for line in r.read(1 << 16).decode("utf-8", "ignore").split():
                if re.match(r"^https?://[A-Za-z0-9.\-]+(:\d+)?/[A-Za-z0-9._/\-]*ubuntu/?$", line):
                    cands.append(line.rstrip("/") + "/")
    except Exception:  # noqa: BLE001
        pass
    cands = [current, "http://archive.ubuntu.com/ubuntu/"] + [c for c in cands if c != current][:6]
    seen, results = set(), []
    for c in cands:
        if c in seen:
            continue
        seen.add(c)
        t = _timed_get(c, code)
        if t is not None:
            results.append((t, c))
    os.makedirs(os.path.dirname(MIRROR_STAMP), exist_ok=True)
    open(MIRROR_STAMP, "w").close()
    if not results:
        return 0
    results.sort()
    best_t, best = results[0]
    cur_t = next((t for t, c in results if c == current), None)
    if best == current or (cur_t is not None and best_t > cur_t * 0.75):
        return 0                                    # o atual já é rápido o bastante
    stamp = time.strftime("%Y%m%d-%H%M%S")
    bdir = os.path.join(BACKUP_DIR, stamp)
    os.makedirs(bdir, exist_ok=True)
    for f in files:
        shutil.copy2(f, os.path.join(bdir, os.path.basename(f)))
        new = MIRROR_RE.sub(lambda m: best if m.group(0).rstrip("/") + "/" == current else m.group(0), texts[f])
        if new != texts[f]:
            tmp = f + ".mainuan-new"
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(new)
            shutil.copymode(f, tmp)
            os.replace(tmp, f)
    rc = subprocess.run(["/usr/bin/apt-get", "update", "-o", "Acquire::Languages=none", "-o", "Acquire::Retries=2"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900).returncode
    if rc != 0:                                     # o novo espelho falhou: repõe o original
        for f in files:
            shutil.copy2(os.path.join(bdir, os.path.basename(f)), f)
        subprocess.run(["/usr/bin/apt-get", "update"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
        return 5
    return 0


# ---------------------------------------------------------------- pasta /appimage
APPDIR = "/appimage"
AI_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._+()-]{0,200}\.[Aa]pp[Ii]mage$")


def _chattr(flag, *paths):
    """Atributo imutável (melhor esforço: nem todos os sistemas de ficheiros o suportam)."""
    try:
        subprocess.run(["chattr", flag] + [p for p in paths if os.path.lexists(p)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError):
        pass


def _ai_files():
    try:
        return [os.path.join(APPDIR, n) for n in sorted(os.listdir(APPDIR))
                if AI_NAME_RE.match(n) and os.path.isfile(os.path.join(APPDIR, n))
                and not os.path.islink(os.path.join(APPDIR, n))]
    except OSError:
        return []


def ai_unlock():
    os.makedirs(APPDIR, exist_ok=True)
    _chattr("-i", APPDIR, *_ai_files())


def ai_lock():
    """Regra: enquanto houver AppImages configuradas, a pasta e o seu conteúdo ficam
    com dono root, sem escrita para o utilizador e imutáveis. Sem AppImages, a pasta fica livre."""
    os.makedirs(APPDIR, exist_ok=True)
    files = _ai_files()
    os.chown(APPDIR, 0, 0)
    os.chmod(APPDIR, 0o755)
    for f in files:
        os.chown(f, 0, 0)
        os.chmod(f, 0o755)
    if files:
        _chattr("+i", *files)
        _chattr("+i", APPDIR)


def _caller():
    try:
        uid = int(os.environ.get("PKEXEC_UID", ""))
        return uid, pwd.getpwuid(uid).pw_gid
    except (ValueError, KeyError):
        return None, None


def _open_as_caller(path):
    """Abre o ficheiro de origem com as permissões do utilizador (nunca como root)."""
    uid, gid = _caller()
    if uid is None or uid == 0:
        return None
    os.setegid(gid)
    os.seteuid(uid)
    try:
        return os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError:
        return None
    finally:
        os.seteuid(0)
        os.setegid(0)


def ai_put(argv):
    if len(argv) < 2 or not AI_NAME_RE.match(argv[1]) or "/" in argv[1]:
        return 2
    src, name = argv[0], argv[1]
    replace = len(argv) > 2 and argv[2] == "replace"
    if not os.path.isabs(src) or os.path.realpath(src).startswith(APPDIR + "/"):
        return 2
    fd = _open_as_caller(src)
    if fd is None:
        return 2
    try:
        st = os.fstat(fd)
        if not os.path.isfile(src) or st.st_size < 1024:
            return 2
        with os.fdopen(os.dup(fd), "rb") as f:
            if f.read(4) != b"\x7fELF":
                return 2
            f.seek(0)
            ai_unlock()
            dest = os.path.join(APPDIR, name)
            if os.path.lexists(dest) and not replace:
                ai_lock()
                return 17
            tmp = dest + ".mainuan-part"
            with open(tmp, "wb") as out:
                shutil.copyfileobj(f, out, 1 << 20)
            os.chown(tmp, 0, 0)
            os.chmod(tmp, 0o755)
            os.replace(tmp, dest)
    except Exception as exc:  # noqa: BLE001
        print(exc, file=sys.stderr)
        try:
            os.unlink(os.path.join(APPDIR, name + ".mainuan-part"))
        except OSError:
            pass
        ai_lock()
        return 1
    finally:
        os.close(fd)
    ai_lock()
    return 0


def ai_rm(argv):
    if len(argv) != 1 or not AI_NAME_RE.match(argv[0]) or "/" in argv[0]:
        return 2
    target = os.path.join(APPDIR, argv[0])
    if os.path.islink(target) or os.path.realpath(target) != target:
        return 2
    try:
        ai_unlock()
        if os.path.isfile(target):
            os.unlink(target)
    except OSError as exc:
        print(exc, file=sys.stderr)
        ai_lock()
        return 1
    ai_lock()
    return 0


def appimage_main(argv):
    if not argv:
        return 2
    if argv[0] == "put":
        return ai_put(argv[1:])
    if argv[0] == "rm":
        return ai_rm(argv[1:])
    if argv[0] == "sync":
        ai_unlock()
        ai_lock()
        return 0
    return 2


# ---------------------------------------------------------------- atualização da própria loja
SELF_PACKAGE = "mainuan-store"


def self_update(argv):
    """Instala uma nova versão da própria Mainuan Store a partir de um .deb descarregado.

    Usa `dpkg -i` seguido de `apt-get install -f -y` (em vez de `apt install`), para atualizar por
    cima da versão atual mesmo com o pacote protegido/bloqueado, sem mexer nas proteções do sistema
    (não usa apt-mark). O .deb é copiado para uma pasta privada do root antes de ser verificado."""
    if len(argv) < 2 or not valid_cancel(argv[0]):
        return 2
    cancel, src = argv[0], argv[1]
    sha = argv[2].lower() if len(argv) > 2 else ""
    if sha and not re.fullmatch(r"[0-9a-f]{64}", sha):
        return 2
    if not os.path.isabs(src) or not src.endswith(".deb") or "\0" in src:
        return 2
    fd = _open_as_caller(src)
    if fd is None:
        return 2
    work = tempfile.mkdtemp(prefix="mainuan-store-", dir="/var/tmp")
    try:
        os.chmod(work, 0o700)
        deb = os.path.join(work, SELF_PACKAGE + ".deb")
        digest = hashlib.sha256()
        with os.fdopen(fd, "rb") as fin, open(deb, "wb") as out:
            while True:
                chunk = fin.read(1 << 20)
                if not chunk:
                    break
                digest.update(chunk)
                out.write(chunk)
        if sha and digest.hexdigest() != sha:
            print("sha256 mismatch", file=sys.stderr)
            return 3
        info = subprocess.run(["/usr/bin/dpkg-deb", "-f", deb, "Package", "Version"],
                              capture_output=True, text=True)
        fields = dict(l.split(": ", 1) for l in info.stdout.splitlines() if ": " in l)
        if info.returncode != 0 or fields.get("Package", "").strip() != SELF_PACKAGE:
            print("not a mainuan-store package", file=sys.stderr)
            return 4
        version = fields.get("Version", "").strip()
        rc = run_guarded("/usr/bin/dpkg", ["-i", deb], cancel)
        if rc == 130:
            return rc
        # corrige dependências em falta (e conclui configurações pendentes)
        rc2 = run_guarded("/usr/bin/apt-get", ["install", "-f", "-y", "-o", "Dpkg::Options::=--force-confold"], cancel)
        if rc2 == 130:
            return rc2
        st = subprocess.run(["/usr/bin/dpkg-query", "-W", "-f=${db:Status-Abbrev}\t${Version}", SELF_PACKAGE],
                            capture_output=True, text=True)
        status, _, now = st.stdout.partition("\t")
        return 0 if status.startswith("ii") and now.strip() == version else (rc2 or rc or 1)
    except Exception as exc:  # noqa: BLE001
        print(exc, file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


FW_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,60}$")


def fwupd_main(argv):
    """Ativar/desativar um repositório de firmware (fwupd) sem pedir palavra-passe."""
    if len(argv) != 2 or argv[0] not in ("enable-remote", "disable-remote") or not FW_RE.match(argv[1]):
        return 2
    return subprocess.run(["/usr/bin/fwupdmgr", argv[0], "-y", argv[1]], timeout=120).returncode


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "appimage":
        return appimage_main(argv[1:])
    if argv and argv[0] == "selfupdate":
        return self_update(argv[1:]) if AUTH else 2
    if argv and argv[0] == "serve":
        return serve()
    if argv and argv[0] == "fwupd":
        return fwupd_main(argv[1:])
    if argv and argv[0] == "mirror":
        return fast_mirror(argv[1:])
    if argv and argv[0] in ("apt", "flatpak"):
        if len(argv) < 3 or not valid_cancel(argv[1]):
            return 2
        args = argv[2:]
        if argv[0] == "apt":
            return run_guarded("/usr/bin/apt-get", args, argv[1]) if valid_apt(args) else 2
        return run_guarded("/usr/bin/flatpak", args, argv[1], use_pty=True) if valid_flatpak(args) else 2
    return toggle_main(argv)


if __name__ == "__main__":
    sys.exit(main())
