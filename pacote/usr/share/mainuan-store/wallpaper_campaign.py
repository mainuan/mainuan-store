#!/usr/bin/python3
"""Mainuan Store - campanhas de wallpapers (sem menu, sem opções).

Cada campanha é uma pasta em /usr/share/mainuan-store/wallpapers/<id>/ com um campanha.json e um
wallpaper por idioma (pt_PT, pt_BR, en, fr, es; outros idiomas usam o inglês). Os wallpapers também
ficam na secção de wallpapers do sistema (/usr/share/wallpapers/Mainuan-...).

Corre como o utilizador, pelo temporizador mainuan-store-wallpaper.timer (30 s depois de entrar na
sessão, de hora a hora e à meia-noite) e logo depois de a loja ser instalada/atualizada (postinst):

  * campanha ativa e ainda não aplicada -> guarda o wallpaper atual de cada ambiente de trabalho e
    aplica o wallpaper da campanha no idioma do sistema (só o fundo do ambiente de trabalho, não o
    ecrã de bloqueio);
  * campanha terminada (ou já removida da loja) -> repõe o wallpaper que estava antes (do tema, do
    layout ou escolhido pelo utilizador). Se entretanto o utilizador escolheu outro wallpaper, não mexe.

Cada campanha só é aplicada uma vez: se o utilizador mudar o wallpaper durante a campanha, fica a
escolha dele.
"""
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.realpath(__file__))
CAMPAIGNS = os.environ.get("MAINUAN_WALLPAPERS_DIR") or os.path.join(BASE, "wallpapers")
HOME = os.path.expanduser("~")
STATE = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(HOME, ".local", "share"),
                     "mainuan-store", "wallpaper-campaign.json")
APPLETSRC = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config"),
                         "plasma-org.kde.plasma.desktop-appletsrc")
LANGS = ("pt_PT", "pt_BR", "en", "fr", "es")
IMAGE = "org.kde.image"


def log(*a):
    print("[mainuan-wallpaper]", *a, flush=True)


# ---------- campanhas ----------
def parse_time(v):
    if not v:
        return None
    return dt.datetime.fromisoformat(str(v))           # hora local do computador


def campaigns():
    out = []
    for path in sorted(glob.glob(os.path.join(CAMPAIGNS, "*", "campanha.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                c = json.load(f)
            c["_dir"] = os.path.dirname(path)
            c.setdefault("id", os.path.basename(c["_dir"]))
            out.append(c)
        except (OSError, ValueError):
            continue
    return out


def is_active(c, now):
    start, end = parse_time(c.get("inicio")), parse_time(c.get("fim"))
    return (start is None or now >= start) and (end is None or now <= end)


def system_lang():
    """Idioma do sistema (o mesmo critério da loja); fora dos 5 idiomas -> inglês."""
    try:
        sys.path.insert(0, BASE)
        from backend import detect_lang
        code = detect_lang()
    except Exception:  # noqa: BLE001
        raw = os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LANG") or ""
        raw = raw.split(":")[0].split(".")[0]
        code = "pt_BR" if raw.startswith("pt_BR") else "pt_PT" if raw.startswith("pt") else raw[:2]
    return code if code in LANGS else "en"


def wallpaper_for(c, lang):
    files = c.get("wallpapers") or {}
    name = files.get(lang) or files.get(c.get("idioma_por_defeito") or "en") or next(iter(files.values()), "")
    path = os.path.join(c["_dir"], name) if name else ""
    return path if path and os.path.isfile(path) else ""


# ---------- estado ----------
def load_state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)


# ---------- Plasma ----------
def read_desktops():
    """{id do ambiente de trabalho: {"plugin": ..., "image": ...}} lido do appletsrc do Plasma."""
    groups, cur = {}, None
    try:
        with open(APPLETSRC, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if line.startswith("["):
                    cur = tuple(re.findall(r"\[([^\]]*)\]", line))
                    groups.setdefault(cur, {})
                elif cur is not None and "=" in line:
                    k, v = line.split("=", 1)
                    groups[cur][k.strip()] = v
    except OSError:
        return {}
    out = {}
    for g, vals in groups.items():
        if len(g) == 2 and g[0] == "Containments" and "wallpaperplugin" in vals:
            plugin = vals.get("wallpaperplugin") or IMAGE
            gen = groups.get(("Containments", g[1], "Wallpaper", IMAGE, "General"), {})
            out[g[1]] = {"plugin": plugin, "image": gen.get("Image", "")}
    return out


def plasma_ready():
    if not shutil.which("gdbus"):
        return False
    r = subprocess.run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus", "--object-path",
                        "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.NameHasOwner",
                        "org.kde.plasmashell"], capture_output=True, text=True, timeout=10, check=False)
    return r.returncode == 0 and "true" in r.stdout


def evaluate(js):
    r = subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.plasmashell", "--object-path",
                        "/PlasmaShell", "--method", "org.kde.PlasmaShell.evaluateScript", js],
                       capture_output=True, text=True, timeout=30, check=False)
    if r.returncode != 0:
        log("evaluateScript falhou:", r.stderr.strip())
    return r.returncode == 0


def apply_image(uri):
    js = ("var ds = desktops();"
          "for (var i = 0; i < ds.length; i++) {"
          "  var d = ds[i];"
          "  d.wallpaperPlugin = 'org.kde.image';"
          "  d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General'];"
          "  d.writeConfig('Image', %s);"
          "}") % json.dumps(uri)
    if evaluate(js):
        return True
    tool = shutil.which("plasma-apply-wallpaperimage")
    if tool:
        return subprocess.run([tool, uri.replace("file://", "", 1)], capture_output=True,
                              timeout=30, check=False).returncode == 0
    return False


def restore(saved):
    """Repõe, por ambiente de trabalho, o plugin e a imagem guardados."""
    js = ("var saved = %s;"
          "var ds = desktops();"
          "for (var i = 0; i < ds.length; i++) {"
          "  var d = ds[i]; var s = saved[String(d.id)];"
          "  if (!s) continue;"
          "  d.currentConfigGroup = ['Wallpaper', 'org.kde.image', 'General'];"
          "  d.writeConfig('Image', s.image);"
          "  d.wallpaperPlugin = s.plugin;"
          "}") % json.dumps(saved)
    return evaluate(js)


# ---------- principal ----------
def wait_plasma(limit=120):
    end = time.time() + limit
    while time.time() < end:
        if plasma_ready():
            return True
        time.sleep(5)
    return False


def finish(state):
    """Campanha terminada: repõe só onde o wallpaper da campanha ainda está aplicado."""
    uri = state.get("uri", "")
    now = read_desktops()
    todo = {cid: s for cid, s in (state.get("saved") or {}).items()
            if cid in now and now[cid]["plugin"] == IMAGE and now[cid]["image"] == uri}
    if todo and not restore(todo):
        return False
    done = set(state.get("done_ids") or [])
    done.add(state.get("id", ""))
    save_state({"done_ids": sorted(x for x in done if x)})
    log("campanha terminada; wallpaper anterior reposto em", len(todo), "ambiente(s) de trabalho")
    return True


def main():
    desktop = (os.environ.get("XDG_CURRENT_DESKTOP", "") + os.environ.get("XDG_SESSION_DESKTOP", "")).upper()
    if "KDE" not in desktop and "PLASMA" not in desktop:
        return 0                                          # só no KDE Plasma
    if not wait_plasma():
        log("Plasma não está pronto; tenta mais tarde")
        return 0
    now = dt.datetime.now()
    state = load_state()
    active = sorted((c for c in campaigns() if is_active(c, now)), key=lambda c: c.get("fim") or "9999")
    current = active[0] if active else None

    # 1) campanha aplicada que já terminou (ou que saiu da loja): repõe o anterior
    if state.get("id") and (current is None or current["id"] != state["id"]):
        if not finish(state):
            return 1
        state = load_state()

    # 2) campanha ativa ainda não aplicada: guarda o atual e aplica o do idioma do sistema
    if current and current["id"] != state.get("id") and current["id"] not in (state.get("done_ids") or []):
        path = wallpaper_for(current, system_lang())
        if not path:
            return 0
        uri = "file://" + path
        saved = {cid: s for cid, s in read_desktops().items()}
        if apply_image(uri):
            save_state({"id": current["id"], "uri": uri, "saved": saved, "applied": int(time.time()),
                        "done_ids": state.get("done_ids") or []})
            log("campanha", current["id"], "aplicada:", os.path.basename(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
