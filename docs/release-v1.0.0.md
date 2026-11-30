# YouTube Toolkit v1.0.0

**Español** · [English](#english) · [Asturianu](#asturianu)

## Español

Primera versión pública de YouTube Toolkit: sube vídeos a YouTube con la API
oficial y descarga vídeo, audio o subtítulos desde la terminal.

### Novedades

- **CLI `yt`**: `auth`, `upload`, `download`, `list` con metadatos completos
  (título, descripción, etiquetas, categoría, privacidad, miniatura, playlist y
  publicación programada).
- **Menú interactivo `yt-menu`** con 9 opciones, en español, inglés y asturiano.
- **Windows (.NET 8)**: `yt-tool.exe` autocontenido, sin instalar .NET.
- **Dependencias automáticas**: comprueba e instala yt-dlp y FFmpeg; en Linux sin
  `sudo` descarga un FFmpeg estático en `~/.local/bin`.
- **Token caducado**: abre el panel de credenciales de Google Cloud, borra el
  token y ofrece reautorizar.
- **Documentación trilingüe**: tutorial DOCX con imágenes, guía didáctica en
  Markdown y README en ES/EN/AST.

### Descargas

| Archivo | Contenido |
|---|---|
| `YouTubeTool-v1.0.0.zip` | Paquete completo (Linux, macOS y Windows) |
| `YouTubeTool-v1.0.0-win64.zip` | Solo Windows: `yt-tool.exe` + documentación |

### Inicio rápido

```bash
unzip YouTubeTool-v1.0.0.zip
cd YouTubeTool-v1.0.0
./yt-menu
```

En Windows: descomprime `YouTubeTool-v1.0.0-win64.zip`, copia
`client_secret.json` junto a `yt-tool.exe` y ejecútalo.

### Requisito previo

Crear un proyecto en Google Cloud, habilitar YouTube Data API v3 y descargar
`client_secret.json` de tipo «Aplicación de escritorio». Sigue el tutorial de
`docs/`.

---

## English

First public release: upload videos to YouTube with the official API and
download video, audio or subtitles from the terminal.

### Highlights

- **`yt` CLI**: `auth`, `upload`, `download`, `list` with full metadata.
- **Interactive `yt-menu`** with 9 options in Spanish, English and Asturian.
- **Windows (.NET 8)**: self-contained `yt-tool.exe`, no .NET install needed.
- **Automatic dependencies**: checks and installs yt-dlp and FFmpeg.
- **Expired token**: opens the Google Cloud credentials panel, clears the token
  and offers to authorise again.
- **Trilingual docs**: illustrated DOCX tutorial, Markdown guide and READMEs.

### Downloads

| File | Contents |
|---|---|
| `YouTubeTool-v1.0.0.zip` | Full package (Linux, macOS and Windows) |
| `YouTubeTool-v1.0.0-win64.zip` | Windows only: `yt-tool.exe` + docs |

### Quick start

```bash
unzip YouTubeTool-v1.0.0.zip
cd YouTubeTool-v1.0.0
./yt-menu
```

---

## Asturianu

Primera versión pública: xubi vídeos a YouTube cola API oficial y descarga
vídeu, audiu o subtítulos dende la terminal.

### Novedaes

- **CLI `yt`**: `auth`, `upload`, `download`, `list` con metadatos completos.
- **Menú interactivu `yt-menu`** con 9 opciones n'asturianu, español ya inglés.
- **Windows (.NET 8)**: `yt-tool.exe` autoconteníu, ensin instalar .NET.
- **Dependencies automátiques**: comprueba ya instala yt-dlp y FFmpeg.
- **Token caducáu**: abre'l panel de credenciales de Google Cloud, borra'l token
  y ufre reautorizar.
- **Documentación trillingüe**: tutorial DOCX con imáxenes, guía en Markdown y
  READMEs.

### Descargues

| Ficheru | Conteníu |
|---|---|
| `YouTubeTool-v1.0.0.zip` | Paquete completu (Linux, macOS y Windows) |
| `YouTubeTool-v1.0.0-win64.zip` | Namás Windows: `yt-tool.exe` + documentación |

### Aniciu rápidu

```bash
unzip YouTubeTool-v1.0.0.zip
cd YouTubeTool-v1.0.0
./yt-menu
```
