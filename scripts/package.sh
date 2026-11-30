#!/usr/bin/env bash
# Empaqueta las releases en dist/ (Linux/macOS + Windows).
set -euo pipefail

VERSION="${1:-1.0.0}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"
STAGE="$DIST/stage"
NAME="YouTubeTool-v${VERSION}"

rm -rf "$STAGE"
mkdir -p "$STAGE/$NAME/docs" "$STAGE/${NAME}-win64/docs" "$DIST"

# --- Paquete universal ------------------------------------------------------ #
cd "$ROOT"
cp README.md README.en.md README.ast.md CHANGELOG.md MIRROR.md \
   yt yt-menu yt-menu.cmd yt.py yt_menu.py \
   requirements.txt client_secret.example.json "$STAGE/$NAME/"
chmod +x "$STAGE/$NAME/yt" "$STAGE/$NAME/yt-menu"
cp -r locales "$STAGE/$NAME/"
cp docs/README.md docs/*.docx docs/guia-didactica.*.md "$STAGE/$NAME/docs/"
cp -r docs/img "$STAGE/$NAME/docs/"
cp dist/windows/yt-tool.exe "$STAGE/$NAME/windows/yt-tool.exe" 2>/dev/null || {
  mkdir -p "$STAGE/$NAME/windows"
  cp dist/windows/yt-tool.exe "$STAGE/$NAME/windows/yt-tool.exe"
}
cp windows/README.md "$STAGE/$NAME/windows/README.md"

cat > "$STAGE/$NAME/INICIO-RAPIDO.txt" <<'TXT'
YOUTUBE TOOLKIT v1.0.0 — INICIO RÁPIDO
======================================

1. Linux / macOS
   ./yt-menu            Menú interactivo
   ./yt --help          Línea de comandos
   ./yt auth            Autorizar la cuenta

2. Windows
   windows/yt-tool.exe  Menú interactivo (no requiere instalar .NET)

3. Configuración de Google (una sola vez)
   Lee docs/tutorial-configuracion-youtube.es.docx (también en EN y AST).
   Descarga client_secret.json y guárdalo junto al programa.

4. Si la clave caduca
   La app abre sola el panel de Google Cloud y ofrece reautorizar.

Documentación: docs/
Idiomas: español (README.md), English (README.en.md), Asturianu (README.ast.md)
TXT

# --- Paquete Windows -------------------------------------------------------- #
WIN="$STAGE/${NAME}-win64"
cp dist/windows/yt-tool.exe "$WIN/yt-tool.exe"
cp client_secret.example.json "$WIN/"
cp windows/README.md "$WIN/README.md"
cp -r docs/img "$WIN/docs/"
cp docs/README.md docs/*.docx docs/guia-didactica.*.md "$WIN/docs/"

cat > "$WIN/INICIO-RAPIDO.txt" <<'TXT'
YOUTUBE TOOLKIT v1.0.0 PARA WINDOWS
===================================

1. Copia client_secret.json junto a yt-tool.exe
   (o en %APPDATA%\YtTool\client_secret.json).
2. Ejecuta yt-tool.exe y usa el menú.
3. La primera vez descarga yt-dlp y FFmpeg si faltan.

Guía: docs/tutorial-configuracion-youtube.es.docx
Idiomas del menú: 7) Cambiar idioma (ES / EN / AST)
TXT

cd "$STAGE"
zip -qr9 "$DIST/$NAME.zip" "$NAME"
zip -qr9 "$DIST/${NAME}-win64.zip" "${NAME}-win64"
cd "$DIST"
rm -rf "$STAGE"

ls -lh "$DIST/$NAME.zip" "$DIST/${NAME}-win64.zip"
