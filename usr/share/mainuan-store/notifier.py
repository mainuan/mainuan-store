"""Notificação de atualizações (org.freedesktop.Notifications).

A notificação fica visível até as atualizações terminarem. O serviço da bandeja cria-a pela
sua própria ligação D-Bus (só quem a cria recebe o clique) e guarda aqui o identificador, para
que qualquer processo da loja (janela ou bandeja) a feche de imediato (CloseNotification, via
gdbus) quando já não há atualizações pendentes.
"""
import os
import shutil
import subprocess

CACHE_DIR = os.path.join(os.path.expanduser("~"), ".cache", "mainuan-store")
# Fica em XDG_RUNTIME_DIR, que termina com a sessão: os ids das notificações recomeçam em cada
# sessão, e um id antigo fecharia a notificação de outro programa.
ID_FILE = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or CACHE_DIR, "mainuan-store-notify-id")
DEST = "org.freedesktop.Notifications"
PATH = "/org/freedesktop/Notifications"


def available():
    return bool(shutil.which("gdbus"))


def _call(method, *args):
    cmd = ["gdbus", "call", "--session", "--dest", DEST, "--object-path", PATH,
           "--method", DEST + "." + method, *map(str, args)]
    try:
        r = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.SubprocessError):
        return ""
    return r.stdout if r.returncode == 0 else ""


def load_id():
    try:
        with open(ID_FILE, encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def save_id(n):
    try:
        os.makedirs(os.path.dirname(ID_FILE), exist_ok=True)
        with open(ID_FILE, "w", encoding="utf-8") as f:
            f.write(str(int(n)))
    except OSError:
        pass


def close_saved():
    """Fecha a notificação de atualizações, se existir."""
    n = load_id()
    if n and available():
        _call("CloseNotification", n)
    try:
        os.remove(ID_FILE)
    except OSError:
        pass

