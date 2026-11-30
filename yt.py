#!/usr/bin/env python3
"""yt - subir y descargar vídeos de YouTube desde la línea de comandos.

Subcomandos:
  auth      Autoriza la cuenta de Google y guarda el token OAuth.
  upload    Sube un vídeo con la API oficial de YouTube Data v3.
  download  Descarga vídeos/audio/subtítulos con yt-dlp.
  list      Lista los vídeos subidos en tu canal.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import random
import re
import socket
import ssl
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CLIENT_SECRET = BASE_DIR / "client_secret.json"
DEFAULT_TOKEN = BASE_DIR / "token.json"
GOOGLE_PANEL_URL = "https://console.cloud.google.com/apis/credentials"
GOOGLE_CONSENT_URL = "https://console.cloud.google.com/apis/credentials/consent"

UPLOAD_SCOPE = "https://www.googleapis.com/auth/youtube.upload"
READONLY_SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
SCOPES = [UPLOAD_SCOPE, READONLY_SCOPE]

CHUNK_SIZE = 8 * 1024 * 1024  # múltiplo de 256 KB, requerido por la API
RETRIABLE_STATUS = {500, 502, 503, 504}


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def die(message: str, code: int = 1) -> None:
    eprint(f"Error: {message}")
    raise SystemExit(code)


def human_bytes(n: float | None) -> str:
    if not n:
        return "0 B"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024
    return f"{n:.1f} TB"


def default_client_secret() -> Path:
    return Path(os.environ.get("YT_CLIENT_SECRET", DEFAULT_CLIENT_SECRET)).expanduser()


def default_token() -> Path:
    return Path(os.environ.get("YT_TOKEN", DEFAULT_TOKEN)).expanduser()


def open_browser(url: str) -> None:
    """Abre una URL en el navegador por defecto del sistema."""
    import webbrowser

    try:
        if not webbrowser.open(url):
            eprint(f"Abre esta URL en el navegador: {url}")
    except Exception:  # noqa: BLE001
        eprint(f"Abre esta URL en el navegador: {url}")


def open_google_panel(consent: bool = False) -> None:
    """Abre el panel de administración de Google Cloud (credenciales o consentimiento)."""
    url = GOOGLE_CONSENT_URL if consent else GOOGLE_PANEL_URL
    eprint("Abriendo el panel de administración de Google Cloud...")
    open_browser(url)


def is_invalid_grant(exc: Exception) -> bool:
    text = str(exc).lower()
    return "invalid_grant" in text or "token has been expired or revoked" in text


def iso_utc(value: str) -> str:
    """Convierte una fecha ISO (o 'YYYY-MM-DD HH:MM') a RFC3339 UTC."""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        die(f"fecha no válida: {value!r} (usa p. ej. 2026-12-01T18:00:00Z)")
    if dt.tzinfo is None:
        dt = dt.astimezone()  # asume hora local del sistema
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"no existe el archivo {path}")
    except json.JSONDecodeError as exc:
        die(f"JSON no válido en {path}: {exc}")


# --------------------------------------------------------------------------- #
# Autenticación OAuth
# --------------------------------------------------------------------------- #
def get_credentials(args) -> "google.oauth2.credentials.Credentials":
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    token_path = Path(args.token).expanduser()
    creds = None

    if token_path.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path))
        except ValueError as exc:
            eprint(f"Aviso: token ilegible ({exc}); se volverá a autorizar.")
            creds = None

        # Si el token no tiene todos los scopes necesarios, hay que reautorizar.
        if creds and creds.scopes and not set(SCOPES).issubset(creds.scopes):
            eprint("Aviso: el token no tiene todos los permisos necesarios; reautorizando.")
            creds = None

    if creds and not creds.valid:
        if creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as exc:  # noqa: BLE001
                if is_invalid_grant(exc):
                    eprint(
                        "La clave ha caducado o fue revocada (invalid_grant). "
                        "Se abrirá el panel de Google Cloud para que la renueves."
                    )
                    open_google_panel()
                eprint(f"Aviso: no se pudo refrescar el token ({exc}); reautorizando.")
                creds = None
        else:
            creds = None

    if not creds or not creds.valid:
        secret_path = Path(args.client_secret).expanduser()
        if not secret_path.exists():
            die(
                f"no existe {secret_path}.\n"
                "Descarga el client_secret.json de Google Cloud (OAuth, tipo 'Desktop app') "
                "y colócalo ahí, o pasa --client-secret RUTA."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
        creds = flow.run_local_server(
            port=args.port,
            open_browser=not args.no_browser,
            authorization_prompt_message="Abre esta URL para autorizar:\n{url}",
            success_message="Autorización completada. Ya puedes cerrar la pestaña.",
        )
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")
        try:
            token_path.chmod(0o600)
        except OSError:
            pass
        print(f"Token guardado en {token_path}")

    return creds


def youtube_client(args):
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=get_credentials(args))


def cmd_auth(args) -> None:
    yt = youtube_client(args)
    resp = yt.channels().list(part="snippet,statistics", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        print("Autorizado, pero la cuenta no tiene canal de YouTube.")
        return
    ch = items[0]
    sn, st = ch["snippet"], ch.get("statistics", {})
    print("Autorización correcta.")
    print(f"  Canal       : {sn['title']} ({ch['id']})")
    print(f"  Suscriptores: {st.get('subscriberCount', '?')}")
    print(f"  Vídeos      : {st.get('videoCount', '?')}")


# --------------------------------------------------------------------------- #
# Subida
# --------------------------------------------------------------------------- #
CATEGORY_IDS = {
    "film": "1", "autos": "2", "music": "10", "pets": "15", "sports": "17",
    "short-movies": "18", "travel": "19", "gaming": "20", "people": "22",
    "comedy": "23", "entertainment": "24", "news": "25", "howto": "26",
    "education": "27", "science": "28", "nonprofits": "29",
}


def _retry_sleep(attempt: int) -> None:
    delay = min(2 ** attempt, 30) + random.uniform(0, 0.5)
    eprint(f"  reintento en {delay:.1f}s...")
    time.sleep(delay)


def resumable_upload(insert_request, total: int, label: str = "Subiendo") -> dict:
    """Ejecuta una subida reanudable mostrando progreso y reintentando errores 5xx."""
    from googleapiclient.errors import HttpError
    from httplib2 import HttpLib2Error

    response = None
    retry = 0
    last_pct = -1

    while response is None:
        try:
            status, response = insert_request.next_chunk()
            if status:
                pct = int(status.progress() * 100)
                if pct != last_pct:
                    last_pct = pct
                    sent = int(status.resumable_progress)
                    line = f"\r  {label}: {pct:3d}%  ({human_bytes(sent)} / {human_bytes(total)})"
                    if sys.stdout.isatty():
                        print(line, end="", flush=True)
                    elif pct % 10 == 0:
                        print(line.strip(), flush=True)
            if response is not None:
                if sys.stdout.isatty():
                    print()
                return response
        except HttpError as exc:
            status_code = getattr(exc.resp, "status", None)
            if status_code not in RETRIABLE_STATUS or retry >= 10:
                raise
            eprint(f"Error HTTP {status_code} durante la subida.")
            retry += 1
            _retry_sleep(retry)
        except (HttpLib2Error, socket.timeout, ssl.SSLError, ConnectionError) as exc:
            if retry >= 10:
                raise
            eprint(f"Error de red durante la subida: {exc}")
            retry += 1
            _retry_sleep(retry)

    return response


def cmd_upload(args) -> None:
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    video = Path(args.file).expanduser()
    if not video.is_file():
        die(f"no existe el vídeo {video}")

    meta = load_json(Path(args.metadata)) if args.metadata else {}

    def pick(key, cli_value, default=None):
        return cli_value if cli_value is not None else meta.get(key, default)

    title = pick("title", args.title) or video.stem
    description = pick("description", args.description, "")
    if args.description_file:
        description = Path(args.description_file).expanduser().read_text(encoding="utf-8")
    tags = args.tags if args.tags is not None else meta.get("tags", [])
    category = CATEGORY_IDS.get(str(args.category).lower(), str(args.category))
    privacy = args.privacy or meta.get("privacy", "private")
    language = args.language or meta.get("language")
    made_for_kids = args.made_for_kids or bool(meta.get("madeForKids", False))
    license_ = args.license or meta.get("license", "youtube")

    if len(title) > 100:
        die(f"el título supera 100 caracteres ({len(title)})")
    if len(description) > 5000:
        die(f"la descripción supera 5000 caracteres ({len(description)})")
    if sum(len(t) for t in tags) > 500:
        die("los tags superan los 500 caracteres en total")
    if privacy not in {"public", "unlisted", "private"}:
        die(f"privacidad no válida: {privacy}")
    if args.publish_at:
        if privacy != "private":
            die("--publish-at requiere --privacy private (así lo exige YouTube)")
        publish_at = iso_utc(args.publish_at)
    else:
        publish_at = None

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category,
        },
        "status": {
            "privacyStatus": privacy,
            "license": license_,
            "selfDeclaredMadeForKids": made_for_kids,
            "embeddable": not args.not_embeddable,
        },
    }
    if language:
        body["snippet"]["defaultLanguage"] = language
        body["snippet"]["defaultAudioLanguage"] = language
    if publish_at:
        body["status"]["publishAt"] = publish_at
    if args.made_for_kids:
        body["status"]["selfDeclaredMadeForKids"] = True

    mime = mimetypes.guess_type(video.name)[0] or "video/*"
    print(f"Vídeo      : {video} ({human_bytes(video.stat().st_size)})")
    print(f"Título     : {title}")
    print(f"Privacidad : {privacy}" + (f" (programado: {publish_at})" if publish_at else ""))
    print(f"Categoría  : {category}   Idioma: {language or '-'}")

    youtube = youtube_client(args)

    media = MediaFileUpload(str(video), mimetype=mime, chunksize=CHUNK_SIZE, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    try:
        response = resumable_upload(request, media.size())
    except HttpError as exc:
        detail = exc.content.decode("utf-8", "replace") if exc.content else str(exc)
        if exc.resp.status == 401 or "invalid_grant" in detail.lower():
            open_google_panel()
        die(f"YouTube rechazó la subida (HTTP {exc.resp.status}):\n{detail}")

    video_id = response["id"]
    print(f"Subido: https://youtu.be/{video_id}")

    if args.thumbnail:
        thumb = Path(args.thumbnail).expanduser()
        if not thumb.is_file():
            eprint(f"Aviso: no existe la miniatura {thumb}; se omite.")
        else:
            try:
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MediaFileUpload(str(thumb)),
                ).execute()
                print("Miniatura establecida.")
            except HttpError as exc:
                eprint(f"Aviso: no se pudo poner la miniatura ({exc.resp.status}).")

    if args.playlist:
        try:
            youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": args.playlist,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }
                },
            ).execute()
            print(f"Añadido a la playlist {args.playlist}.")
        except HttpError as exc:
            eprint(f"Aviso: no se pudo añadir a la playlist ({exc.resp.status}).")

    print(f"ID: {video_id}")


# --------------------------------------------------------------------------- #
# Descarga
# --------------------------------------------------------------------------- #
def _quality_format(quality: str) -> str:
    if quality in {"best", "max"}:
        return "bestvideo*+bestaudio/best"
    m = re.fullmatch(r"(\d{3,4})p?", quality)
    if not m:
        die(f"calidad no válida: {quality} (usa 144, 360, 480, 720, 1080, 1440, 2160 o best)")
    h = m.group(1)
    return f"bestvideo[height<={h}]+bestaudio/best[height<={h}]"


def _download_hook(d: dict) -> None:
    if d.get("status") == "downloading":
        pct = (d.get("_percent_str") or "").strip()
        speed = (d.get("_speed_str") or "").strip()
        eta = (d.get("_eta_str") or "").strip()
        line = f"\r  {pct:>8}  {speed:>12}  ETA {eta:>9}"
        if sys.stdout.isatty():
            print(line, end="", flush=True)
        else:
            print(line.strip(), flush=True)
    elif d.get("status") == "finished":
        if sys.stdout.isatty():
            print()
        print(f"  Descargado: {d.get('filename')}")


def cmd_download(args) -> None:
    try:
        import yt_dlp
    except ImportError:
        die("falta yt-dlp. Ejecuta: ./yt  (instala las dependencias) o pip install yt-dlp")

    out_dir = Path(args.output).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    opts: dict = {
        "outtmpl": str(out_dir / "%(title).150B [%(id)s].%(ext)s"),
        "noplaylist": not args.playlist,
        "progress_hooks": [_download_hook],
        "ignoreerrors": False,
        "retries": 5,
        "fragment_retries": 5,
        "concurrent_fragment_downloads": args.jobs,
        "restrictfilenames": args.restrict_filenames,
        "windowsfilenames": False,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }

    if args.audio_only:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": args.audio_format,
                "preferredquality": args.audio_quality,
            }
        ]
    else:
        opts["format"] = _quality_format(args.quality)
        opts["merge_output_format"] = args.merge_format

    if args.subs or args.auto_subs:
        opts["writesubtitles"] = True
        opts["writeautomaticsub"] = True
        opts["subtitleslangs"] = [s.strip() for s in args.sub_langs.split(",") if s.strip()]
        opts["subtitlesformat"] = args.sub_format
        if args.embed_subs:
            opts["postprocessors"] = opts.get("postprocessors", []) + [
                {"key": "FFmpegEmbedSubtitle"}
            ]

    if args.cookies_from_browser:
        opts["cookiesfrombrowser"] = (args.cookies_from_browser,)
    if args.archive:
        opts["download_archive"] = str(Path(args.archive).expanduser())
    if args.playlist_items:
        opts["playlist_items"] = args.playlist_items
    if args.proxy:
        opts["proxy"] = args.proxy

    urls = list(args.urls)
    if args.batch_file:
        batch = Path(args.batch_file).expanduser()
        if not batch.is_file():
            die(f"no existe el archivo de lotes {batch}")
        urls += [ln.strip() for ln in batch.read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]

    if not urls:
        die("no indicaste ninguna URL")

    print(f"Destino: {out_dir}")
    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            code = ydl.download(urls)
        except yt_dlp.utils.DownloadError as exc:
            die(str(exc))
    if code:
        raise SystemExit(code)


# --------------------------------------------------------------------------- #
# Listado de vídeos propios
# --------------------------------------------------------------------------- #
def cmd_list(args) -> None:
    youtube = youtube_client(args)
    ch = youtube.channels().list(part="contentDetails", mine=True).execute()
    items = ch.get("items", [])
    if not items:
        die("la cuenta autorizada no tiene canal")
    uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    resp = youtube.playlistItems().list(
        part="snippet,contentDetails",
        playlistId=uploads,
        maxResults=min(args.max, 50),
    ).execute()

    rows = []
    for it in resp.get("items", []):
        sn = it["snippet"]
        vid = sn["resourceId"]["videoId"]
        rows.append((sn["publishedAt"][:10], vid, sn["title"]))

    if not rows:
        print("No hay vídeos en el canal.")
        return
    for date, vid, title in rows:
        print(f"{date}  {vid}  {title}")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def common_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--client-secret", default=str(default_client_secret()),
                   help="ruta a client_secret.json (defecto: %(default)s)")
    p.add_argument("--token", default=str(default_token()),
                   help="ruta donde guardar el token OAuth (defecto: %(default)s)")
    p.add_argument("--port", type=int, default=0,
                   help="puerto local para el callback OAuth (0 = automático)")
    p.add_argument("--no-browser", action="store_true",
                   help="no abrir el navegador; copia la URL manualmente")
    return p


def build_parser() -> argparse.ArgumentParser:
    common = common_parser()
    parser = argparse.ArgumentParser(
        prog="yt",
        description="Sube y descarga vídeos de YouTube desde la línea de comandos.",
        epilog="Ejemplos:\n"
               "  ./yt auth\n"
               "  ./yt upload video.mp4 --title 'Mi vídeo' --privacy unlisted\n"
               "  ./yt download 'https://youtu.be/ID' --quality 1080 --subs\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_auth = sub.add_parser("auth", parents=[common],
                            help="autoriza la cuenta de Google (OAuth)")
    p_auth.set_defaults(func=cmd_auth)

    p_up = sub.add_parser("upload", parents=[common],
                          help="sube un vídeo a YouTube")
    p_up.add_argument("file", help="archivo de vídeo a subir")
    p_up.add_argument("--title", help="título (máx. 100 caracteres; defecto: nombre del archivo)")
    p_up.add_argument("--description", help="descripción (máx. 5000 caracteres)")
    p_up.add_argument("--description-file", help="lee la descripción de un archivo de texto")
    p_up.add_argument("--tags", nargs="*", default=None, help="etiquetas separadas por espacios")
    p_up.add_argument("--category", default="22",
                      help="ID numérico o alias: music, gaming, education, people... (defecto: 22)")
    p_up.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None,
                      help="visibilidad (defecto: private)")
    p_up.add_argument("--publish-at", metavar="FECHA",
                      help="programa la publicación, p. ej. 2026-12-01T18:00:00Z "
                           "(requiere --privacy private)")
    p_up.add_argument("--thumbnail", help="imagen JPG/PNG para la miniatura (máx. 2 MB)")
    p_up.add_argument("--playlist", help="ID de playlist donde añadir el vídeo")
    p_up.add_argument("--language", help="código de idioma, p. ej. es o en")
    p_up.add_argument("--license", choices=["youtube", "creativeCommon"], default=None,
                      help="licencia del vídeo (defecto: youtube)")
    p_up.add_argument("--made-for-kids", action="store_true",
                      help="marcar como contenido para niños")
    p_up.add_argument("--not-embeddable", action="store_true",
                      help="no permitir insertar el vídeo en otras webs")
    p_up.add_argument("--metadata", help="JSON con valores por defecto "
                                         "(title, description, tags, privacy, language, license)")
    p_up.set_defaults(func=cmd_upload)

    p_dl = sub.add_parser("download", help="descarga vídeos, audio o subtítulos")
    p_dl.add_argument("urls", nargs="*", help="una o más URLs de YouTube")
    p_dl.add_argument("-o", "--output", default=".", help="carpeta de destino (defecto: .)")
    p_dl.add_argument("-q", "--quality", default="best",
                      help="144, 360, 480, 720, 1080, 1440, 2160 o best (defecto: best)")
    p_dl.add_argument("--audio-only", action="store_true", help="extrae solo el audio")
    p_dl.add_argument("--audio-format", default="mp3", help="formato de audio (defecto: mp3)")
    p_dl.add_argument("--audio-quality", default="192", help="bitrate de audio (defecto: 192)")
    p_dl.add_argument("--merge-format", default="mp4", help="contenedor final (defecto: mp4)")
    p_dl.add_argument("--subs", action="store_true", help="descarga subtítulos")
    p_dl.add_argument("--auto-subs", action="store_true", help="incluye subtítulos automáticos")
    p_dl.add_argument("--sub-langs", default="es.*,en.*",
                      help="idiomas de subtítulos (defecto: es.*,en.*)")
    p_dl.add_argument("--sub-format", default="srt/vtt/best", help="formato de subtítulos")
    p_dl.add_argument("--embed-subs", action="store_true", help="incrusta los subtítulos")
    p_dl.add_argument("--playlist", action="store_true", help="descarga la playlist completa")
    p_dl.add_argument("--playlist-items", help="rango de elementos, p. ej. 1-5,8")
    p_dl.add_argument("--batch-file", help="archivo con una URL por línea")
    p_dl.add_argument("--archive", help="archivo de descargas para no repetir vídeos")
    p_dl.add_argument("--cookies-from-browser", metavar="NAVEGADOR",
                      help="usa cookies de firefox, chrome, brave... (vídeos privados)")
    p_dl.add_argument("--proxy", help="proxy, p. ej. socks5://127.0.0.1:9050")
    p_dl.add_argument("--jobs", type=int, default=1, help="fragmentos concurrentes (defecto: 1)")
    p_dl.add_argument("--restrict-filenames", action="store_true",
                      help="nombres de archivo sin espacios ni acentos")
    p_dl.set_defaults(func=cmd_download)

    p_ls = sub.add_parser("list", parents=[common], help="lista los vídeos de tu canal")
    p_ls.add_argument("-n", "--max", type=int, default=25,
                      help="número de vídeos a mostrar (defecto: 25)")
    p_ls.set_defaults(func=cmd_list)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except KeyboardInterrupt:
        eprint("\nCancelado.")
        raise SystemExit(130)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        eprint(f"Error inesperado: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
