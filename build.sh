#!/bin/sh
# Gera o pacote DEB da Mainuan Store a partir da pasta pacote/ para a pasta release/.
# As campanhas de wallpapers (pacote/usr/share/mainuan-store/wallpapers/) são preparadas por
# ferramentas/campanhas.py: as que já terminaram ficam de fora do pacote.
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n 's/^Version: //p' pacote/DEBIAN/control)
OUT="release/mainuan-store_${VERSION}_all.deb"
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
mkdir -p release
cp -a pacote/. "$STAGE/"
find "$STAGE" -name __pycache__ -type d -prune -exec rm -rf {} +
python3 ferramentas/campanhas.py "$STAGE"
find "$STAGE" -type d -exec chmod 755 {} +
find "$STAGE" -type f -exec chmod 644 {} +
chmod 755 "$STAGE"/DEBIAN/postinst "$STAGE"/DEBIAN/postrm \
          "$STAGE"/usr/bin/mainuan-store "$STAGE"/usr/bin/mainuan-store-tray \
          "$STAGE"/usr/share/mainuan-store/appimage-run \
          "$STAGE"/usr/share/mainuan-store/helper.py "$STAGE"/usr/share/mainuan-store/helper-auth.py \
          "$STAGE"/usr/share/mainuan-store/main.py "$STAGE"/usr/share/mainuan-store/wallpaper_campaign.py
dpkg-deb --root-owner-group -Zxz --build "$STAGE" "$OUT"
echo "Criado: $OUT"
