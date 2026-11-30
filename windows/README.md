# YouTube Toolkit para Windows (.NET 8)

Aplicación de consola con menú interactivo en español, inglés y asturiano.

## Requisitos

- Windows 10 u 11 de 64 bits.
- No hace falta instalar .NET: el ejecutable publicado es autocontenido.
- `client_secret.json` de tipo **Aplicación de escritorio** (ver tutorial).

## Uso

1. Descomprime `YouTubeTool-v1.0.0-win64.zip`.
2. Copia `client_secret.json` junto a `yt-tool.exe` o en `%APPDATA%\YtTool\`.
3. Ejecuta `yt-tool.exe`.

Al arrancar comprueba **yt-dlp** y **FFmpeg**; si faltan, los descarga en
`%LOCALAPPDATA%\YtTool\bin`. El token OAuth se guarda en `%APPDATA%\YtTool\token`.

Si la clave caduca (`invalid_grant`), la app abre el panel de credenciales de
Google Cloud, borra el token y ofrece volver a autorizar.

## Compilar desde el código

```powershell
dotnet publish YtTool.csproj -c Release -r win-x64 --self-contained true `
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true `
  -o ..\..\dist\windows
```

En Linux/macOS también se puede compilar para Windows si está instalado el SDK:

```bash
dotnet publish YtTool.csproj -c Release -r win-x64 --self-contained true \
  -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true \
  -o ../../dist/windows
```

## Estructura del código

| Archivo | Contenido |
|---|---|
| `Program.cs` | Menú, configuración y flujo de cada opción. |
| `Auth.cs` | OAuth 2.0, token, detección de `invalid_grant` y apertura del panel. |
| `Uploader.cs` | Subida reanudable, miniatura y playlist. |
| `Downloader.cs` | Ejecución de yt-dlp y listado de archivos. |
| `Dependencies.cs` | Detección y descarga de yt-dlp/FFmpeg. |
| `I18n.cs` | Carga de los JSON de `locales/`. |
| `Ui.cs` | Entrada/salida de consola. |

## Pruebas realizadas

- Compilación en Release sin errores.
- Arranque del menú en español, inglés y asturiano.
- Descarga real de vídeo MP4 mediante yt-dlp.
- Publicación autocontenida `win-x64` generada correctamente.

La subida real requiere credenciales OAuth y no se puede automatizar en las pruebas.
