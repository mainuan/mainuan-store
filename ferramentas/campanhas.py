#!/usr/bin/env python3
"""Prepara as campanhas de wallpapers para o pacote DEB (usado pelo build.sh).

Para cada pasta pacote/usr/share/mainuan-store/wallpapers/<id>/ com um campanha.json:
  * campanha já terminada (data "fim" no passado) -> é retirada do pacote (sai na atualização seguinte);
  * campanha ativa ou futura -> cada wallpaper passa a ser um pacote de wallpaper do KDE em
    /usr/share/wallpapers/Mainuan-<id>-<idioma>/ (aparece na secção de wallpapers do sistema) e o
    campanha.json fica a apontar para esse ficheiro (sem cópias repetidas).

Uso: campanhas.py <pasta-do-pacote-temporária>
"""
import datetime as dt
import json
import os
import shutil
import sys

try:
    from PIL import Image
except ImportError:          # sem python3-pil: assume 4K
    Image = None

LANG_NAMES = {"pt_PT": "Português (Portugal)", "pt_BR": "Português (Brasil)", "en": "English",
              "fr": "Français", "es": "Español"}


def main(root):
    base = os.path.join(root, "usr", "share", "mainuan-store", "wallpapers")
    if not os.path.isdir(base):
        return 0
    now = dt.datetime.now()
    for cid in sorted(os.listdir(base)):
        cdir = os.path.join(base, cid)
        cfile = os.path.join(cdir, "campanha.json")
        if not os.path.isfile(cfile):
            continue
        with open(cfile, encoding="utf-8") as f:
            c = json.load(f)
        end = dt.datetime.fromisoformat(c["fim"]) if c.get("fim") else None
        if end and end < now:
            shutil.rmtree(cdir)
            print("campanha %s terminou em %s: retirada do pacote" % (cid, c["fim"]))
            continue
        names = c.get("nome") or {}
        for lang, fname in list((c.get("wallpapers") or {}).items()):
            src = os.path.join(cdir, fname)
            if not os.path.isfile(src):
                raise SystemExit("falta o wallpaper %s da campanha %s" % (fname, cid))
            w, h = Image.open(src).size if Image else (3840, 2160)
            pid = "Mainuan-%s-%s" % (cid.title().replace("_", "-"), lang.replace("_", "-"))
            pdir = os.path.join(root, "usr", "share", "wallpapers", pid)
            os.makedirs(os.path.join(pdir, "contents", "images"), exist_ok=True)
            ext = os.path.splitext(fname)[1].lower()
            dst = os.path.join(pdir, "contents", "images", "%dx%d%s" % (w, h, ext))
            shutil.move(src, dst)
            title = "%s — %s" % (names.get(lang) or names.get("en") or pid, LANG_NAMES.get(lang, lang))
            with open(os.path.join(pdir, "metadata.json"), "w", encoding="utf-8") as f:
                json.dump({"KPlugin": {"Id": pid, "Name": title,
                                       "Authors": [{"Name": "Equipa Mainuan"}]}}, f, ensure_ascii=False, indent=2)
            c["wallpapers"][lang] = "/" + os.path.relpath(dst, root)
        with open(cfile, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=2)
        print("campanha %s: %d wallpapers até %s" % (cid, len(c["wallpapers"]), c.get("fim") or "sem fim"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
