"""Mainuan Store - avisos de atualizações (ícone na área de notificações).

Arranca pelo temporizador de utilizador mainuan-store-updates.timer: 1 minuto depois do início da
sessão gráfica e, depois, de 3 em 3 horas. Atualiza as listas (sem palavra-passe) e procura
atualizações do sistema (APT), Flatpak, AppImage, firmware e apps Mainuan (GitHub); se houver, mostra
logo a notificação e um ícone na bandeja com o número de atualizações. Sem atualizações, termina.
Quando as atualizações são instaladas (pela loja ou por outro programa), o ícone desaparece logo.
Ao clicar no ícone (ou na notificação) abre a Mainuan Store no menu Atualizações.
"""
import json
import os
import socket
import sys
import threading
import time

import backend as be
import iconcolor
import notifier
from strings import EN, STRINGS

RETRY_S = 15                            # sem rede ainda: tenta de novo a cada 15 s
MAX_RETRIES = 40                        # (até ~10 minutos)
INTERVAL_MS = 3 * 60 * 60 * 1000        # com o ícone visível: volta a procurar de 3 em 3 horas
DPKG_DIR = "/var/lib/dpkg"              # muda quando se instala/remove um pacote (loja, Discover, apt)
TIMER = "mainuan-store-updates.timer"
# Na pasta de execução da sessão: uma sessão nova volta a avisar das atualizações pendentes.
NOTIFIED = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or be.CACHE_DIR, "mainuan-store-notified.json")
UPDATES = os.path.join(be.CACHE_DIR, "updates.json")


def tr(key, **kw):
    text = STRINGS.get(be.detect_lang(), {}).get(key) or EN.get(key, key)
    return text.format(**kw) if kw else text


def online():
    for host in ("api.github.com", "deb.debian.org", "1.1.1.1"):
        try:
            socket.create_connection((host, 443), 3).close()
            return True
        except OSError:
            continue
    return False


def collect(backend, refresh=False):
    """Lista de atualizações; None se não houver rede ou a verificação falhar.
    Sem refresh, usa as listas do APT do sistema (o apt-daily.timer atualiza-as todos os dias)."""
    try:
        if not online():
            return None
        return backend.collect_updates(refresh=refresh)
    except Exception:  # noqa: BLE001
        return None


def load_notified():
    try:
        with open(NOTIFIED, encoding="utf-8") as f:
            return set(json.load(f))
    except (OSError, ValueError):
        return set()


def save_notified(ids):
    try:
        with open(NOTIFIED, "w", encoding="utf-8") as f:
            json.dump(list(ids), f)
    except OSError:
        pass


def clear_notice():
    """Sem atualizações: a notificação anterior desaparece."""
    save_notified([])
    notifier.close_saved()


def run_tray(backend, items):
    """Ícone e notificação enquanto houver atualizações; termina quando acabam."""
    import dbus
    from dbus.mainloop.glib import DBusGMainLoop
    from PySide6.QtCore import QDir, QFileSystemWatcher, QLockFile, QObject, QProcess, QRectF, Qt, QTimer, Signal
    from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPen
    from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

    def make_icon(n):
        """Logo da loja com um círculo vermelho e o número de atualizações."""
        icon = QIcon()
        base_icon = QIcon(iconcolor.svg_path(iconcolor.detect()))
        text = "99+" if n > 99 else str(n)
        for size in (22, 32, 48, 64, 128):
            pm = base_icon.pixmap(size, size)
            p = QPainter(pm)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            d = size * 0.58
            w = d if len(text) == 1 else d * (0.62 + 0.38 * len(text))
            rect = QRectF(size - w - 0.5, size - d - 0.5, w, d)
            p.setPen(QPen(QColor("#ffffff"), max(1.0, size / 28.0)))
            p.setBrush(QColor("#e53935"))
            p.drawRoundedRect(rect, d / 2, d / 2)
            f = QFont()
            f.setBold(True)
            f.setPixelSize(max(7, int(d * (0.64 if len(text) == 1 else 0.5))))
            p.setFont(f)
            p.setPen(QColor("#ffffff"))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
            p.end()
            icon.addPixmap(pm)
        return icon

    def open_store():
        # Num scope próprio: ao terminar, o serviço da bandeja não leva consigo a loja nem o que ela abriu.
        QProcess.startDetached("systemd-run", ["--user", "--scope", "--slice=app.slice", "--quiet", "--",
                                               "mainuan-store", "--page", "updates"])

    class Tray(QObject):
        resultReady = Signal(list)

        def __init__(self, app):
            super().__init__()
            self.app = app
            self.backend = backend
            self.checking = False
            self.tray = QSystemTrayIcon()
            self.tray.activated.connect(self.on_activated)
            self.tray.messageClicked.connect(open_store)
            self.menu = QMenu()
            self.menu.addAction(tr("tray_open")).triggered.connect(open_store)
            self.menu.addAction(tr("tray_check")).triggered.connect(lambda: self.check(refresh=True))
            self.menu.addSeparator()
            self.menu.addAction(tr("tray_quit")).triggered.connect(self.stop)
            self.tray.setContextMenu(self.menu)
            self.resultReady.connect(lambda found: self.apply(found, True))
            self.timer = QTimer(self)
            self.timer.setInterval(INTERVAL_MS)
            self.timer.timeout.connect(lambda: self.check(refresh=True))
            self.timer.start()
            # clique na notificação: o Plasma só o envia à ligação que a criou (ver notify())
            DBusGMainLoop(set_as_default=True)
            self.bus = dbus.SessionBus()
            self.bus.add_signal_receiver(self.on_action, "ActionInvoked", notifier.DEST, path=notifier.PATH)
            # a loja (janela) atualiza este ficheiro quando procura/aplica atualizações
            self.watch = QFileSystemWatcher([be.CACHE_DIR])
            self.watch.directoryChanged.connect(lambda path: self.load_cache() if path == be.CACHE_DIR else None)
            self._cache_mtime = os.path.getmtime(UPDATES) if os.path.exists(UPDATES) else 0
            # pacotes instalados por outro programa (Discover, apt): volta a contar sem descarregar listas
            self.dpkg_wait = QTimer(self)
            self.dpkg_wait.setSingleShot(True)
            self.dpkg_wait.setInterval(8000)
            self.dpkg_wait.timeout.connect(lambda: self.check(refresh=False))
            if os.path.isdir(DPKG_DIR):
                self.watch.addPath(DPKG_DIR)
                self.watch.directoryChanged.connect(self.on_dir_changed)

        def on_dir_changed(self, path):
            if path == DPKG_DIR:
                self.dpkg_wait.start()

        def check(self, refresh=False):
            if self.checking:
                return
            self.checking = True

            def job():
                found = collect(self.backend, refresh)
                self.checking = False
                if found is not None:
                    self.resultReady.emit(found)
            threading.Thread(target=job, daemon=True).start()

        def load_cache(self, *_):
            try:
                mt = os.path.getmtime(UPDATES)
                if mt == self._cache_mtime:
                    return
                self._cache_mtime = mt
                with open(UPDATES, encoding="utf-8") as f:
                    data = json.load(f)
                self.apply(list(data.get("items", [])), False)
            except (OSError, ValueError):
                pass

        def apply(self, found, notify):
            n = len(found)
            if n == 0:
                clear_notice()
                self.tray.hide()
                self.app.quit()                  # o temporizador volta a verificar mais tarde
                return
            title = tr("tray_one") if n == 1 else tr("tray_many", n=n)
            self.tray.setIcon(make_icon(n))
            self.tray.setToolTip("Mainuan Store\n" + title)
            self.tray.show()
            ids = [i.get("id", "") for i in found]
            old = load_notified()
            if notify and any(i not in old for i in ids):
                names = [i.get("name", "") for i in found][:4]
                body = ", ".join(names) + ("…" if n > 4 else "")
                if not self.notify(title, body):
                    self.tray.showMessage(title, body, make_icon(n), 15000)
            if notify or not old:
                save_notified(ids)

        def notify(self, title, body):
            """Mostra (ou substitui) a notificação pela ligação de self.bus. Devolve o id ou 0."""
            try:
                server = self.bus.get_object(notifier.DEST, notifier.PATH, introspect=False)
                nid = int(server.Notify("Mainuan Store", notifier.load_id(), "mainuan-store", title, body,
                                        ["default", tr("tray_open")], {"desktop-entry": "mainuan-store"}, 0,
                                        dbus_interface=notifier.DEST, signature="susssasa{sv}i", timeout=8))
            except dbus.DBusException:
                return 0
            notifier.save_id(nid)
            return nid

        def on_action(self, nid, action):
            if action == "default" and nid == notifier.load_id():
                open_store()

        def on_activated(self, reason):
            if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick,
                          QSystemTrayIcon.ActivationReason.MiddleClick):
                open_store()

        def stop(self):
            """«Parar avisos de atualizações»: até ao fim desta sessão."""
            QProcess.startDetached("systemctl", ["--user", "stop", TIMER])
            notifier.close_saved()
            self.app.quit()

    app = QApplication(sys.argv)
    app.setApplicationName("Mainuan Store Updates")
    app.setQuitOnLastWindowClosed(False)
    lock = QLockFile(os.path.join(QDir.tempPath(), "mainuan-store-tray-%d.lock" % os.getuid()))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        return 0            # já está a correr
    tray = Tray(app)
    tray.apply(items, True)
    return app.exec()


def main():
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return 0
    backend = be.Backend("")
    if not backend.notifyUpdates:
        return 0
    iconcolor.apply_user_icons(iconcolor.detect())   # ícone da loja conforme a cor do sistema
    items = collect(backend, refresh=True)           # listas atualizadas: apanha atualizações novas
    retries = 0
    while items is None and retries < MAX_RETRIES:   # no arranque a rede pode ainda não estar pronta
        retries += 1
        time.sleep(RETRY_S)
        items = collect(backend, refresh=True)
    if not items:
        if items is not None:
            clear_notice()
        return 0
    return run_tray(backend, items)


if __name__ == "__main__":
    sys.exit(main())
