#!/usr/bin/env bash
#
# install.sh — installe la commande `laz` (LaZagne Tool Kit) sur le système.
#
# Ce script :
#   1. vérifie la présence de Python 3
#   2. rend laz.py exécutable
#   3. crée un lien /usr/local/bin/laz pour pouvoir lancer `laz` partout
#
# Il N'installe PAS les outils Kali eux-mêmes : pour ça, lance ensuite
#   laz --install --run --update
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$SCRIPT_DIR/laz.py"
BIN_DIR="/usr/local/bin"
LINK="$BIN_DIR/laz"

echo "[*] LaZagne Tool Kit — installation"

# 1. Python 3
if ! command -v python3 >/dev/null 2>&1; then
    echo "[!] python3 introuvable. Installe-le d'abord (ex : sudo apt install python3)." >&2
    exit 1
fi
echo "[+] python3 : $(python3 --version)"

# 2. Rendre le script exécutable
if [ ! -f "$TARGET" ]; then
    echo "[!] laz.py introuvable à côté de ce script ($TARGET)." >&2
    exit 1
fi
chmod +x "$TARGET"
echo "[+] laz.py rendu exécutable"

# 3. Lien dans le PATH
if [ -w "$BIN_DIR" ]; then
    ln -sf "$TARGET" "$LINK"
else
    echo "[*] Droits admin requis pour écrire dans $BIN_DIR"
    sudo ln -sf "$TARGET" "$LINK"
fi
echo "[+] Commande 'laz' installée : $LINK -> $TARGET"

echo
echo "[✓] Terminé. Essaie :"
echo "      laz --categories"
echo "      laz --install --run --update   # installe les outils Kali manquants"
