#!/bin/sh
# Gera o pacote DEB da Mainuan Store a partir da pasta pacote/ para a pasta release/.
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n 's/^Version: //p' pacote/DEBIAN/control)
OUT="release/mainuan-store_${VERSION}_all.deb"
mkdir -p release
find pacote -name __pycache__ -type d -prune -exec rm -rf {} +
find pacote -type d -exec chmod 755 {} +
find pacote -type f -exec chmod 644 {} +
chmod 755 pacote/DEBIAN/postinst pacote/DEBIAN/postrm \
          pacote/usr/bin/mainuan-store pacote/usr/bin/mainuan-store-tray \
          pacote/usr/share/mainuan-store/appimage-run \
          pacote/usr/share/mainuan-store/helper.py pacote/usr/share/mainuan-store/helper-auth.py \
          pacote/usr/share/mainuan-store/main.py
dpkg-deb --root-owner-group -Zxz --build pacote "$OUT"
echo "Criado: $OUT"
