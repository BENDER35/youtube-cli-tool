# YouTube Toolkit

[Español](README.md) · [English](README.en.md) · **Asturianu**

Ferramienta de llinia de comandos y menú interactivu pa **xubir vídeos a YouTube** cola API oficial y **descargar vídeu, audiu o subtítulos** con yt-dlp. Interfaz n'**asturianu, español ya inglés**, disponible pa Linux, macOS y Windows.

![Fluxu de configuración](docs/img/ast/01_flow.png)

## Carauterístiques

- **Xubida oficial** con YouTube Data API v3 (OAuth 2.0, xubida reanudable, progresu y reintentos).
- **Menú interactivu** que nun requier recordar argumentos.
- **Descargues** con yt-dlp: MP4 por calidá, MP3, subtítulos y playlists.
- **Comprobación ya instalación automática** de dependencies (yt-dlp, FFmpeg, biblioteques de Python).
- **Si la clave caduca**, abre automáticamente'l panel d'alministración de Google Cloud y ufre reautorizar.
- **Trillingüe**: asturianu (AST), español (ES) ya inglés (EN).
- **Versión Windows en .NET 8** publicada como executable únicu autoconteníu (nun requier instalar .NET).
- Metadatos completos: títulu, descripción, etiquetes, categoría, privacidá, miniatura, playlist y publicación programada.

## Aniciu rápidu (Linux / macOS)

```bash
git clone https://github.com/BENDER35/youtube-cli-tool.git
cd youtube-cli-tool

./yt-menu          # menú interactivu
./yt --help        # CLI clásica
./yt auth          # autorizar la cuenta
```

El llanzador crea `.venv` ya instala les dependencies la primer vegada. Tamién pues facelo a mano:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Windows (.NET)

1. Descarga `YouTubeTool-v1.0.0-win64.zip` dende la páxina de **Releases**.
2. Descomprime nuna carpeta, por exemplu `C:\Users\tu-usuariu\YouTubeTool`.
3. Guarda'l to `client_secret.json` xunto a `yt-tool.exe` (o en `%APPDATA%\YtTool\`).
4. Executa `yt-tool.exe` y usa'l menú.

La primer vegada que descargues vídeu, l'app comprueba si falten **yt-dlp** y **FFmpeg** y descárgalos automáticamente en `%LOCALAPPDATA%\YtTool\bin`.

> Tamién hai una versión Python pa Windows: descomprime'l códigu y executa `yt-menu.cmd`.

## Configurar l'accesu a YouTube (una sola vez)

Necesites crear un proyeutu en Google Cloud, habilitar **YouTube Data API v3**, configurar la pantalla de consentimientu y descargar un **client_secret.json** de tipu «Aplicación d'escritoriu».

La guía completa, con imáxenes y pasu a pasu, ta en:

| Idioma | Tutorial DOCX | Guía didáutica |
|---|---|---|
| Asturianu | [tutorial-configuracion-youtube.ast.docx](docs/tutorial-configuracion-youtube.ast.docx) | [guia-didactica.ast.md](docs/guia-didactica.ast.md) |
| Español | [tutorial-configuracion-youtube.es.docx](docs/tutorial-configuracion-youtube.es.docx) | [guia-didactica.es.md](docs/guia-didactica.es.md) |
| English | [tutorial-configuracion-youtube.en.docx](docs/tutorial-configuracion-youtube.en.docx) | [guia-didactica.en.md](docs/guia-didactica.en.md) |

Resume:

1. Crea un proyeutu en <https://console.cloud.google.com/>.
2. Habilita **YouTube Data API v3**.
3. Configura la pantalla de consentimientu como **Externo** y amiesta la to cuenta como **usuariu de prueba**.
4. Crea credenciales → **ID de cliente de OAuth** → **Aplicación d'escritoriu**.
5. Descarga'l JSON y guárdalu como `client_secret.json`.
6. Executa `./yt auth` (o la opción 4 del menú).

## Usu

### Menú interactivu

```bash
./yt-menu
```

```
1) Xubir un vídeu a YouTube
2) Descargar vídeu, audiu o subtítulos
3) Ver los vídeos del mio canal
4) Autorizar / anovar la cuenta de Google
5) Comprobar ya instalar dependencies
6) Abrir el panel d'alministración de Google
7) Camudar idioma (ES / EN / AST)
8) Abrir la documentación
9) Salir
```

### Llinia de comandos

```bash
./yt auth
./yt upload video.mp4 --title "El mio vídeu" --description "Descripción" \
    --tags tutorial youtube --category education --privacy unlisted \
    --thumbnail portada.jpg --playlist PLxxxxxxxx
./yt download "https://youtu.be/ID" -q 1080 --subs -o descargas
./yt download "https://youtu.be/ID" --audio-only --audio-format mp3
./yt list -n 50
```

| Opción de xubida | Descripción |
|---|---|
| `--privacy public\|unlisted\|private` | Visibilidá (por defeutu `private`). |
| `--publish-at 2026-12-01T18:00:00Z` | Publicación programada (esixe privacidá privada). |
| `--thumbnail`, `--playlist`, `--language` | Miniatura, playlist ya idioma. |
| `--metadata datos.json` | Valores por defeutu en JSON. |

| Opción de descarga | Descripción |
|---|---|
| `-q, --quality 144…2160\|best` | Calidá máxima del vídeu. |
| `--audio-only` | Estrai namás audiu (MP3). |
| `--subs`, `--auto-subs`, `--sub-langs` | Subtítulos manuales/automáticos. |
| `--playlist`, `--batch-file`, `--archive` | Playlists, llotes ya historial. |
| `--cookies-from-browser`, `--proxy` | Conteníu restringío o rede. |

## Dependencies

| Componente | Usu | Instalación automática |
|---|---|---|
| Python 3.10+ | CLI y menú | — |
| google-api-python-client | Xubida | `pip install -r requirements.txt` |
| yt-dlp | Descargues | pip / binariu en Windows |
| FFmpeg | Audiu y xunión de pistes | apt/brew/winget o binariu estáticu |

La opción 5 del menú comprueba too y ufre instalalo. En Linux, si nun hai permisos de `sudo`, descarga un FFmpeg estáticu en `~/.local/bin`.

## Caducidá de la clave

Si'l token caduca o se revoca (`invalid_grant`), l'aplicación:

1. Abre directamente **<https://console.cloud.google.com/apis/credentials>**.
2. Borra el token antiguu.
3. Pregúntate si quies volver autorizar.

Nun fai falta crear credenciales nueves: normalmente basta con repetir l'autorización. Cola app en mou *Testing* el token caduca a los 7 díes; publica l'app pa evitalo.

## Estructura

```
.
├── yt.py                     CLI principal (API oficial)
├── yt_menu.py                Menú interactivu
├── yt / yt-menu              Llanzadores Linux/macOS
├── yt-menu.cmd               Llanzador Windows (Python)
├── locales/                  Traducciones ES / EN / AST
├── docs/                     Tutoriales DOCX, guíes y xeneradores
├── windows/YtTool/           Códigu fonte .NET 8 (C#)
└── requirements.txt
```

## Compilar la versión Windows

```bash
dotnet publish windows/YtTool/YtTool.csproj -c Release -r win-x64 \
  --self-contained true -p:PublishSingleFile=true \
  -p:IncludeNativeLibrariesForSelfExtract=true -o dist/windows
```

Resultáu: `dist/windows/yt-tool.exe` (~35 MB, ensin dependencies de .NET).

## Pruebes

```bash
python3 -m py_compile yt.py yt_menu.py
dotnet build windows/YtTool/YtTool.csproj -c Release
printf '9\n' | ./yt-menu
./yt download "https://www.youtube.com/watch?v=jNQXAC9IVRw" -q 144 -o /tmp/prueba
```

Les xubíes reales requieren `client_secret.json` y autorización OAuth; nun se pueden probar en CI ensin credenciales.

## Seguridá

- `client_secret.json` y `token.json` tán en `.gitignore`.
- Nun compartas el token: da accesu al to canal.
- Xubi namás conteníu propio o con derechos.
- Usa siempre OAuth; nun automatices el login con usuariu y contraseña.

## Documentación

- [Índiz de documentación](docs/README.md)
- [Tutorial de configuración (DOCX, AST)](docs/tutorial-configuracion-youtube.ast.docx)
- [Guía didáutica (Markdown, AST)](docs/guia-didactica.ast.md)

Fecho con curiáu pa xestionar YouTube dende la terminal.
