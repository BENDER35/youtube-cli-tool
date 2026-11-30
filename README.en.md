# YouTube Toolkit

[Español](README.md) · **English** · [Asturianu](README.ast.md)

Command-line tool and interactive menu to **upload videos to YouTube** with the official API and **download video, audio or subtitles** with yt-dlp. Interface in **Spanish, English and Asturian**, available for Linux, macOS and Windows.

![Setup flow](docs/img/en/01_flow.png)

## Features

- **Official upload** through YouTube Data API v3 (OAuth 2.0, resumable upload, progress and retries).
- **Interactive menu** with no arguments to memorise.
- **Downloads** with yt-dlp: MP4 by quality, MP3, subtitles and playlists.
- **Automatic dependency check and installation** (yt-dlp, FFmpeg, Python libraries).
- **Expired key**: automatically opens the Google Cloud admin panel and offers to authorise again.
- **Trilingual**: Spanish, English and Asturian.
- **Windows version in .NET 8** shipped as a self-contained single executable (no .NET install needed).
- Full metadata: title, description, tags, category, privacy, thumbnail, playlist and scheduled publishing.

## Quick start (Linux / macOS)

```bash
git clone https://github.com/BENDER35/youtube-cli-tool.git
cd youtube-cli-tool

./yt-menu          # interactive menu
./yt --help        # classic CLI
./yt auth          # authorise the account
```

The launcher creates `.venv` and installs dependencies on first run. Manual alternative:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Windows (.NET)

1. Download `YouTubeTool-v1.0.0-win64.zip` from the **Releases** page.
2. Extract it, e.g. to `C:\Users\you\YouTubeTool`.
3. Put your `client_secret.json` next to `yt-tool.exe` (or in `%APPDATA%\YtTool\`).
4. Run `yt-tool.exe` and use the menu.

On first download the app checks for **yt-dlp** and **FFmpeg** and installs them automatically in `%LOCALAPPDATA%\YtTool\bin`.

> A Python version for Windows is also included: extract the source and run `yt-menu.cmd`.

## Configure YouTube access (once)

Create a Google Cloud project, enable **YouTube Data API v3**, configure the OAuth consent screen and download a **Desktop app** `client_secret.json`.

Full illustrated guides:

| Language | DOCX tutorial | Didactic guide |
|---|---|---|
| Español | [tutorial-configuracion-youtube.es.docx](docs/tutorial-configuracion-youtube.es.docx) | [guia-didactica.es.md](docs/guia-didactica.es.md) |
| English | [tutorial-configuracion-youtube.en.docx](docs/tutorial-configuracion-youtube.en.docx) | [guia-didactica.en.md](docs/guia-didactica.en.md) |
| Asturianu | [tutorial-configuracion-youtube.ast.docx](docs/tutorial-configuracion-youtube.ast.docx) | [guia-didactica.ast.md](docs/guia-didactica.ast.md) |

Summary:

1. Create a project at <https://console.cloud.google.com/>.
2. Enable **YouTube Data API v3**.
3. Set the consent screen to **External** and add your account as a **test user**.
4. Create credentials → **OAuth client ID** → **Desktop app**.
5. Download the JSON and save it as `client_secret.json`.
6. Run `./yt auth` (or menu option 4).

## Usage

### Interactive menu

```bash
./yt-menu
```

### Command line

```bash
./yt auth
./yt upload video.mp4 --title "My video" --description "Description" \
    --tags tutorial youtube --category education --privacy unlisted \
    --thumbnail cover.jpg --playlist PLxxxxxxxx
./yt download "https://youtu.be/ID" -q 1080 --subs -o downloads
./yt download "https://youtu.be/ID" --audio-only --audio-format mp3
./yt list -n 50
```

| Upload option | Description |
|---|---|
| `--privacy public\|unlisted\|private` | Visibility (default `private`). |
| `--publish-at 2026-12-01T18:00:00Z` | Scheduled publishing (requires private). |
| `--thumbnail`, `--playlist`, `--language` | Thumbnail, playlist and language. |
| `--metadata data.json` | JSON defaults. |

| Download option | Description |
|---|---|
| `-q, --quality 144…2160\|best` | Maximum video quality. |
| `--audio-only` | Extract audio only (MP3). |
| `--subs`, `--auto-subs`, `--sub-langs` | Manual/automatic subtitles. |
| `--playlist`, `--batch-file`, `--archive` | Playlists, batches and history. |
| `--cookies-from-browser`, `--proxy` | Restricted content or network. |

## Dependencies

| Component | Purpose | Automatic install |
|---|---|---|
| Python 3.10+ | CLI and menu | — |
| google-api-python-client | Upload | `pip install -r requirements.txt` |
| yt-dlp | Downloads | pip / Windows binary |
| FFmpeg | Audio and stream merging | apt/brew/winget or static binary |

Menu option 5 checks everything and offers to install it. On Linux without `sudo`, a static FFmpeg is downloaded to `~/.local/bin`.

## Key expiry

If the token expires or is revoked (`invalid_grant`), the app:

1. Opens **<https://console.cloud.google.com/apis/credentials>** directly.
2. Deletes the old token.
3. Asks whether to authorise again.

You do not need new credentials. In *Testing* mode the token expires after 7 days; publish the app to avoid it.

## Project layout

```
.
├── yt.py                     main CLI (official API)
├── yt_menu.py                interactive menu
├── yt / yt-menu              Linux/macOS launchers
├── yt-menu.cmd               Windows Python launcher
├── locales/                  ES / EN / AST translations
├── docs/                     DOCX tutorials, guides and generators
├── windows/YtTool/           .NET 8 source (C#)
└── requirements.txt
```

## Build the Windows version

```bash
dotnet publish windows/YtTool/YtTool.csproj -c Release -r win-x64 \
  --self-contained true -p:PublishSingleFile=true \
  -p:IncludeNativeLibrariesForSelfExtract=true -o dist/windows
```

Output: `dist/windows/yt-tool.exe` (~35 MB, no .NET dependency).

## Tests

```bash
python3 -m py_compile yt.py yt_menu.py
dotnet build windows/YtTool/YtTool.csproj -c Release
printf '9\n' | ./yt-menu
./yt download "https://www.youtube.com/watch?v=jNQXAC9IVRw" -q 144 -o /tmp/test
```

Real uploads need `client_secret.json` and OAuth authorisation, so they cannot be tested in CI without credentials.

## Security

- `client_secret.json` and `token.json` are git-ignored.
- Never share the token: it grants access to your channel.
- Upload only content you own or have rights to.
- Always use OAuth; never automate username/password login.

## Documentation

- [Documentation index](docs/README.md)
- [Setup tutorial (DOCX, English)](docs/tutorial-configuracion-youtube.en.docx)
- [Didactic guide (Markdown, English)](docs/guia-didactica.en.md)

Made with care to manage YouTube from the terminal.
