# Mirror Status
- GitHub: https://github.com/BENDER35/sc_vid_you_sub
- GitLab: https://gitlab.com/BENDER_5000/sc_vid_you_sub

This project is mirrored between GitHub and GitLab for backup and accessibility.


**Español** · [English](README.en.md) · [Asturianu](README.ast.md)

Herramienta de línea de comandos y menú interactivo para **subir vídeos a YouTube** con la API oficial y **descargar vídeo, audio o subtítulos** con yt-dlp. Interfaz en **español, inglés y asturiano**, disponible para Linux, macOS y Windows.

![Flujo de configuración](docs/img/es/01_flow.png)

## Características

- **Subida oficial** con YouTube Data API v3 (OAuth 2.0, subida reanudable, progreso y reintentos).
- **Menú interactivo** que no requiere recordar argumentos.
- **Descargas** con yt-dlp: MP4 por calidad, MP3, subtítulos y playlists.
- **Comprobación e instalación automática** de dependencias (yt-dlp, FFmpeg, librerías de Python).
- **Si la clave caduca**, abre automáticamente el panel de administración de Google Cloud y ofrece reautorizar.
- **Trilingüe**: español (ES), inglés (EN) y asturiano (AST).
- **Versión Windows en .NET 8** publicada como ejecutable único autocontenido (no requiere instalar .NET).
- Metadatos completos: título, descripción, etiquetas, categoría, privacidad, miniatura, playlist y publicación programada.

## Inicio rápido (Linux / macOS)

```bash
git clone https://github.com/BENDER35/youtube-cli-tool.git
cd youtube-cli-tool

./yt-menu          # menú interactivo
./yt --help        # CLI clásica
./yt auth          # autorizar la cuenta
```

El lanzador crea `.venv` e instala las dependencias la primera vez. También puedes hacerlo a mano:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Windows (.NET)

1. Descarga `YouTubeTool-v1.0.0-win64.zip` desde la página de **Releases**.
2. Descomprime en una carpeta, por ejemplo `C:\Users\tu-usuario\YouTubeTool`.
3. Guarda tu `client_secret.json` junto a `yt-tool.exe` (o en `%APPDATA%\YtTool\`).
4. Ejecuta `yt-tool.exe` y usa el menú.

La primera vez que descargues vídeo, la app comprueba si faltan **yt-dlp** y **FFmpeg** y los descarga automáticamente en `%LOCALAPPDATA%\YtTool\bin`.

> También hay una versión Python para Windows: descomprime el código y ejecuta `yt-menu.cmd`.

## Configurar el acceso a YouTube (solo una vez)

Necesitas crear un proyecto en Google Cloud, habilitar **YouTube Data API v3**, configurar la pantalla de consentimiento y descargar un **client_secret.json** de tipo «Aplicación de escritorio».

La guía completa, con imágenes y paso a paso, está en:

| Idioma | Tutorial DOCX | Guía didáctica |
|---|---|---|
| Español | [tutorial-configuracion-youtube.es.docx](docs/tutorial-configuracion-youtube.es.docx) | [guia-didactica.es.md](docs/guia-didactica.es.md) |
| English | [tutorial-configuracion-youtube.en.docx](docs/tutorial-configuracion-youtube.en.docx) | [guia-didactica.en.md](docs/guia-didactica.en.md) |
| Asturianu | [tutorial-configuracion-youtube.ast.docx](docs/tutorial-configuracion-youtube.ast.docx) | [guia-didactica.ast.md](docs/guia-didactica.ast.md) |

Resumen:

1. Crea un proyecto en <https://console.cloud.google.com/>.
2. Habilita **YouTube Data API v3**.
3. Configura la pantalla de consentimiento como **Externo** y añade tu cuenta como **usuario de prueba**.
4. Crea credenciales → **ID de cliente de OAuth** → **Aplicación de escritorio**.
5. Descarga el JSON y guárdalo como `client_secret.json`.
6. Ejecuta `./yt auth` (o la opción 4 del menú).

## Uso

### Menú interactivo

```bash
./yt-menu
```

```
1) Subir un vídeo a YouTube
2) Descargar vídeo, audio o subtítulos
3) Ver los vídeos de mi canal
4) Autorizar / renovar cuenta de Google
5) Comprobar e instalar dependencias
6) Abrir panel de administración de Google
7) Cambiar idioma (ES / EN / AST)
8) Abrir la documentación
9) Salir
```

### Línea de comandos

```bash
./yt auth
./yt upload video.mp4 --title "Mi vídeo" --description "Descripción" \
    --tags tutorial youtube --category education --privacy unlisted \
    --thumbnail portada.jpg --playlist PLxxxxxxxx
./yt download "https://youtu.be/ID" -q 1080 --subs -o descargas
./yt download "https://youtu.be/ID" --audio-only --audio-format mp3
./yt list -n 50
```

Opciones destacadas de subida:

| Opción | Descripción |
|---|---|
| `--privacy public\|unlisted\|private` | Visibilidad (por defecto `private`). |
| `--publish-at 2026-12-01T18:00:00Z` | Publicación programada (exige privacidad privada). |
| `--thumbnail`, `--playlist`, `--language` | Miniatura, playlist e idioma. |
| `--metadata datos.json` | Valores por defecto en JSON. |
| `--made-for-kids`, `--not-embeddable` | Ajustes de audiencia e inserción. |

Opciones destacadas de descarga:

| Opción | Descripción |
|---|---|
| `-q, --quality 144…2160\|best` | Calidad máxima del vídeo. |
| `--audio-only` | Extrae solo audio (MP3). |
| `--subs`, `--auto-subs`, `--sub-langs` | Subtítulos manuales/automáticos. |
| `--playlist`, `--batch-file`, `--archive` | Playlists, lotes e historial. |
| `--cookies-from-browser`, `--proxy` | Contenido restringido o red. |

## Dependencias

| Componente | Uso | Instalación automática |
|---|---|---|
| Python 3.10+ | CLI y menú | — |
| google-api-python-client | Subida | `pip install -r requirements.txt` |
| yt-dlp | Descargas | pip / binario en Windows |
| FFmpeg | Audio y unión de pistas | apt/brew/winget o binario estático |

La opción 5 del menú comprueba todo y ofrece instalarlo. En Linux, si no hay permisos de `sudo`, descarga un FFmpeg estático en `~/.local/bin`.

## Caducidad de la clave

Si el token caduca o se revoca (`invalid_grant`), la aplicación:

1. Abre directamente **<https://console.cloud.google.com/apis/credentials>**.
2. Elimina el token antiguo.
3. Te pregunta si quieres volver a autorizar.

No hace falta crear credenciales nuevas: normalmente basta con repetir la autorización. Con la app en modo *Testing* el token caduca a los 7 días; publica la app para evitarlo.

## Estructura

```
.
├── yt.py                     CLI principal (API oficial)
├── yt_menu.py                Menú interactivo
├── yt                        Lanzador Linux/macOS (CLI)
├── yt-menu                   Lanzador Linux/macOS (menú)
├── yt-menu.cmd               Lanzador Windows (Python)
├── locales/                  Traducciones ES / EN / AST
├── docs/                     Tutoriales DOCX, guías y generadores
│   └── img/{es,en,ast}/      Ilustraciones
├── windows/YtTool/           Código fuente .NET 8 (C#)
├── .github/workflows/        Espejo automático a GitLab
├── CHANGELOG.md              Historial de versiones
└── requirements.txt
```

Espejo: <https://gitlab.com/BENDER_5000/youtube-cli-tool> (ver [MIRROR.md](MIRROR.md)).

## Compilar la versión Windows

```bash
dotnet publish windows/YtTool/YtTool.csproj -c Release -r win-x64 \
  --self-contained true -p:PublishSingleFile=true \
  -p:IncludeNativeLibrariesForSelfExtract=true -o dist/windows
```

Resultado: `dist/windows/yt-tool.exe` (~35 MB, sin dependencias de .NET).

## Pruebas

```bash
# Sintaxis
python3 -m py_compile yt.py yt_menu.py
dotnet build windows/YtTool/YtTool.csproj -c Release

# Menú (sin interacción real)
printf '9\n' | ./yt-menu

# Descarga de prueba
./yt download "https://www.youtube.com/watch?v=jNQXAC9IVRw" -q 144 -o /tmp/prueba
```

Las subidas reales requieren `client_secret.json` y autorización OAuth; no se pueden probar en CI sin credenciales.

## Seguridad

- `client_secret.json` y `token.json` están en `.gitignore`.
- No compartas el token: da acceso a tu canal.
- Sube solo contenido propio o con derechos.
- Usa siempre OAuth; no automatices el login con usuario y contraseña.

## Documentación

- [Índice de documentación](docs/README.md)
- [Tutorial de configuración (DOCX, ES)](docs/tutorial-configuracion-youtube.es.docx)
- [Guía didáctica (Markdown, ES)](docs/guia-didactica.es.md)

Hecho con cariño para gestionar YouTube desde la terminal.


## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.
