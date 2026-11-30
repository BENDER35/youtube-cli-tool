#!/usr/bin/env python3
"""Menú interactivo de YouTube Toolkit (ES / EN / AST).

Comprueba el software necesario al arrancar, lo instala si falta y permite
subir, descargar y listar vídeos sin recordar argumentos de línea de comandos.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import webbrowser
from pathlib import Path
from types import SimpleNamespace

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

import yt  # noqa: E402  (módulo principal del CLI)

VERSION = "1.0.0"
LOCALES_DIR = BASE_DIR / "locales"
SYSTEM = platform.system()  # Linux, Darwin, Windows
IS_WINDOWS = SYSTEM == "Windows"

LOCAL_BIN = Path.home() / (".local/bin" if not IS_WINDOWS else "bin")
FFMPEG_STATIC_URL = "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"


# --------------------------------------------------------------------------- #
# Idioma
# --------------------------------------------------------------------------- #
class I18n:
    def __init__(self, lang: str = "es") -> None:
        self.lang = lang if lang in {"es", "en", "ast"} else "es"
        self.data = self._load(self.lang)
        self.fallback = self._load("es")

    @staticmethod
    def _load(lang: str) -> dict:
        path = LOCALES_DIR / f"{lang}.json"
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def __call__(self, key: str, **kwargs) -> str:
        text = self.data.get(key) or self.fallback.get(key) or key
        try:
            return text.format(**kwargs) if kwargs else text
        except (KeyError, IndexError):
            return text


def config_path() -> Path:
    if IS_WINDOWS:
        base = Path(os.environ.get("APPDATA", Path.home()))
    elif SYSTEM == "Darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "yt-tool" / "config.json"


def load_config() -> dict:
    try:
        return json.loads(config_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_config(cfg: dict) -> None:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


def default_download_dir() -> Path:
    for name in ("Descargas", "Downloads", "Download"):
        candidate = Path.home() / name
        if candidate.is_dir():
            return candidate / "YouTubeTool"
    return Path.home() / "YouTubeTool"


# --------------------------------------------------------------------------- #
# Dependencias
# --------------------------------------------------------------------------- #
def py_packages_ok() -> bool:
    import importlib.util

    return all(
        importlib.util.find_spec(mod)
        for mod in ("googleapiclient", "google_auth_oauthlib", "yt_dlp")
    )


def ffmpeg_path() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for candidate in (LOCAL_BIN / "ffmpeg", LOCAL_BIN / "ffmpeg.exe"):
        if candidate.is_file():
            return str(candidate)
    return None


def ytdlp_path() -> str | None:
    return shutil.which("yt-dlp") or shutil.which("yt-dlp.exe")


def run(cmd: list[str], check: bool = False) -> bool:
    try:
        proc = subprocess.run(cmd, check=check)
        return proc.returncode == 0
    except (OSError, subprocess.CalledProcessError):
        return False


def install_python_packages() -> bool:
    req = BASE_DIR / "requirements.txt"
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade"]
    cmd += ["-r", str(req)] if req.is_file() else [
        "google-api-python-client", "google-auth-oauthlib",
        "google-auth-httplib2", "yt-dlp",
    ]
    return run(cmd)


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as resp, dest.open("wb") as fh:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            fh.write(chunk)
            done += len(chunk)
            if total:
                print(f"\r  {done * 100 // total:3d}%  ({done // 1048576} MB)", end="", flush=True)
    print()


def install_ffmpeg_linux_static() -> bool:
    """Descarga un FFmpeg estático en ~/.local/bin (sin sudo)."""
    try:
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "ffmpeg.tar.xz"
            print("  Descargando FFmpeg estático...")
            _download(FFMPEG_STATIC_URL, archive)
            with tarfile.open(archive, "r:xz") as tar:
                tar.extractall(tmp, filter="data")
            extracted = next(Path(tmp).glob("ffmpeg-*-static"), None)
            if not extracted:
                return False
            LOCAL_BIN.mkdir(parents=True, exist_ok=True)
            for binary in ("ffmpeg", "ffprobe"):
                src = extracted / binary
                if src.is_file():
                    shutil.copy2(src, LOCAL_BIN / binary)
                    (LOCAL_BIN / binary).chmod(0o755)
        return ffmpeg_path() is not None
    except Exception as exc:  # noqa: BLE001
        print(f"  No se pudo descargar FFmpeg: {exc}")
        return False


def install_ffmpeg() -> bool:
    if IS_WINDOWS:
        if shutil.which("winget"):
            if run(["winget", "install", "--id", "Gyan.FFmpeg", "-e",
                    "--accept-source-agreements", "--accept-package-agreements"]):
                return ffmpeg_path() is not None
        print("  Instala FFmpeg con: winget install Gyan.FFmpeg")
        return False
    if SYSTEM == "Darwin" and shutil.which("brew"):
        return run(["brew", "install", "ffmpeg"]) and ffmpeg_path() is not None
    if SYSTEM == "Linux":
        if shutil.which("apt-get") and run(["sudo", "-n", "apt-get", "install", "-y", "ffmpeg"]):
            return ffmpeg_path() is not None
        return install_ffmpeg_linux_static()
    return False


def check_dependencies(ui: I18n, interactive: bool = True) -> bool:
    """Comprueba e intenta instalar lo que falte. Devuelve True si todo está OK."""
    items = [
        (ui("deps.python_pkgs"), py_packages_ok(), install_python_packages),
        (ui("deps.ffmpeg"), ffmpeg_path() is not None, install_ffmpeg),
        (ui("deps.ytdlp"), ytdlp_path() is not None or py_packages_ok(), install_python_packages),
    ]

    print(f"\n== {ui('deps.title')} ==")
    missing = []
    for name, ok, installer in items:
        mark = ui("deps.item.ok") if ok else ui("deps.item.missing")
        print(f"  [{mark:6}] {name}")
        if not ok:
            missing.append((name, installer))

    if not missing:
        print(f"  {ui('deps.all_ok')}")
        return True

    print(f"\n  {ui('deps.some_missing')}")
    if not interactive:
        return False

    answer = ask(ui("deps.install_prompt") + f" [{ui('common.yes')}/{ui('common.no')}]",
                 default=ui("common.yes"))
    if answer.lower() not in {ui("common.yes").lower(), "y", "yes", "s", "si", "sí"}:
        return False

    all_ok = True
    for name, installer in missing:
        print(ui("common.installing", name=name))
        ok = installer()
        print(ui("common.install_ok" if ok else "common.install_fail", name=name))
        all_ok = all_ok and ok

    if not py_packages_ok():
        print(ui("common.manual", cmd=f"{sys.executable} -m pip install -r requirements.txt"))
    if ffmpeg_path() is None:
        cmd = ("winget install Gyan.FFmpeg" if IS_WINDOWS
               else "sudo apt install ffmpeg" if SYSTEM == "Linux"
               else "brew install ffmpeg")
        print(ui("common.manual", cmd=cmd))
    return all_ok


# --------------------------------------------------------------------------- #
# Entrada de datos
# --------------------------------------------------------------------------- #
def ask(label: str, default: str | None = None, required: bool = False) -> str:
    suffix = f" [{default}]" if default not in (None, "") else ""
    while True:
        try:
            value = input(f"{label}{suffix}: ").strip()
        except EOFError:
            return default or ""
        if value:
            return value
        if default is not None:
            return default
        if not required:
            return ""
        print("  (obligatorio)")


def ask_choice(label: str, options: list[tuple[str, str]], default: str = "1") -> str:
    print(f"\n{label}")
    for key, text in options:
        print(f"  {key}) {text}")
    while True:
        value = ask("  >", default=default)
        if value in {key for key, _ in options}:
            return value
        print(f"  {label}: opción no válida")


def confirm(label: str, default_yes: bool = True) -> bool:
    default = "s" if default_yes else "n"
    value = ask(f"{label} [s/n]", default=default).lower()
    return value in {"s", "si", "sí", "y", "yes"}


def pause(text: str) -> None:
    try:
        input(f"\n{text}")
    except EOFError:
        pass


def clear() -> None:
    if sys.stdout.isatty():
        os.system("cls" if IS_WINDOWS else "clear")


# --------------------------------------------------------------------------- #
# Aplicación
# --------------------------------------------------------------------------- #
class App:
    def __init__(self) -> None:
        cfg = load_config()
        self.lang = cfg.get("language", os.environ.get("YT_LANG", "es"))
        self.ui = I18n(self.lang)
        self.client_secret = Path(
            os.environ.get("YT_CLIENT_SECRET", cfg.get("client_secret", BASE_DIR / "client_secret.json"))
        ).expanduser()
        self.token = Path(
            os.environ.get("YT_TOKEN", cfg.get("token", BASE_DIR / "token.json"))
        ).expanduser()
        self.ytdlp = None

    # ---------------------------- utilidades ---------------------------- #
    def t(self, key: str, **kwargs) -> str:
        return self.ui(key, **kwargs)

    def creds_args(self) -> SimpleNamespace:
        return SimpleNamespace(
            client_secret=str(self.client_secret),
            token=str(self.token),
            port=0,
            no_browser=False,
        )

    def get_credentials(self):
        return yt.get_credentials(self.creds_args())

    def service(self):
        from googleapiclient.discovery import build

        return build("youtube", "v3", credentials=self.get_credentials())

    def handle_expired(self) -> bool:
        """Abre el panel de Google y ofrece reautorizar. Devuelve True si se reautorizó."""
        print(f"\n  {self.t('auth.expired')}")
        yt.open_google_panel()
        try:
            if self.token.exists():
                self.token.unlink()
        except OSError:
            pass
        if not confirm(self.t("auth.reauth"), default_yes=True):
            return False
        try:
            self.get_credentials()
            print(self.t("auth.success"))
            return True
        except Exception as exc:  # noqa: BLE001
            print(f"  {self.t('common.error')}: {exc}")
            return False

    def audit_prefix(self, length: int) -> str:
        try:
            return f"\n{self.t('upload.summary')}:\n" + "=" * length
        except Exception:  # noqa: BLE001
            return "\n" + "=" * length

    # ------------------------------ menú ------------------------------- #
    def run(self) -> None:
        if not check_dependencies(self.ui, interactive=True):
            print(f"\n  {self.t('deps.some_missing')}")

        while True:
            self.print_menu()
            try:
                choice = ask(self.t("menu.prompt"), default="").strip()
            except KeyboardInterrupt:
                print()
                break
            if choice in {"9", "q", "Q"}:
                break
            action = {
                "1": self.action_upload,
                "2": self.action_download,
                "3": self.action_list,
                "4": self.action_auth,
                "5": self.action_deps,
                "6": self.action_google,
                "7": self.action_language,
                "8": self.action_docs,
            }.get(choice)
            if not action:
                print(f"  {self.t('common.invalid')}")
                continue
            try:
                action()
            except KeyboardInterrupt:
                print(f"\n  {self.t('common.cancel')}")
            except Exception as exc:  # noqa: BLE001
                print(f"\n  {self.t('common.error')}: {exc}")
            pause(self.t("common.enter"))
        print(self.t("menu.goodbye"))

    def print_menu(self) -> None:
        clear()
        print("=" * 62)
        print(f"  {self.t('menu.title')}  v{VERSION}")
        print(f"  {self.t('menu.subtitle')}")
        print("=" * 62)
        entries = [
            ("1", "upload"), ("2", "download"), ("3", "list"), ("4", "auth"),
            ("5", "deps"), ("6", "google"), ("7", "lang"), ("8", "docs"),
        ]
        for number, key in entries:
            print(f"  {number}) {self.t('menu.opt.' + key)}")
        print(f"  9) {self.t('menu.opt.exit')}")
        print("-" * 62)

    # ----------------------------- acciones ---------------------------- #
    def action_auth(self) -> None:
        print(f"\n== {self.t('auth.title')} ==")
        if not self.client_secret.exists():
            print(f"\n  {self.t('errors.no_client_secret')}")
            yt.open_google_panel()
            pause(self.t("common.enter"))
            return
        print(self.t("auth.starting"))
        try:
            yt_service = self.service()
        except Exception as exc:  # noqa: BLE001
            if yt.is_invalid_grant(exc):
                self.handle_expired()
            else:
                print(f"  {self.t('common.error')}: {exc}")
            return
        resp = yt_service.channels().list(part="snippet", mine=True).execute()
        items = resp.get("items", [])
        if items:
            print(self.t("auth.success"))
            print(self.t("auth.channel", name=items[0]["snippet"]["title"], id=items[0]["id"]))
        else:
            print(self.t("auth.no_channel"))

    def action_upload(self) -> None:
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload

        print(f"\n== {self.t('upload.title')} ==")
        print(f"  {self.t('upload.file_hint')}")
        raw = ask(self.t("upload.file"), required=True).strip().strip("'\"")
        video = Path(raw).expanduser()
        if not video.is_file():
            print(f"  {self.t('common.not_found')}: {video}")
            return

        title = ask(self.t("upload.name"), default=video.stem, required=True)
        description = ask(self.t("upload.desc"), default="")
        tags = ask(self.t("upload.tags"), default="").split()

        privacy_key = ask_choice(self.t("upload.privacy"), [
            ("1", self.t("upload.privacy_public")),
            ("2", self.t("upload.privacy_unlisted")),
            ("3", self.t("upload.privacy_private")),
        ], default="3")
        privacy = {"1": "public", "2": "unlisted", "3": "private"}[privacy_key]

        category = ask(self.t("upload.category"), default="22")
        thumb_raw = ask(self.t("upload.thumb"), default="").strip().strip("'\"")
        playlist = ask(self.t("upload.playlist"), default="").strip()
        publish_at = ask(self.t("upload.publish"), default="").strip()
        if publish_at:
            if privacy != "private":
                print(f"  {self.t('upload.publish_hint')}")
                privacy = "private"
            try:
                publish_at = yt.iso_utc(publish_at)
            except SystemExit:
                print(f"  {self.t('common.invalid')}")
                return

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags,
                "categoryId": yt.CATEGORY_IDS.get(category.lower(), category),
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False,
            },
        }
        if publish_at:
            body["status"]["publishAt"] = publish_at

        print(self.audit_prefix(62))
        print(f"  {self.t('upload.file')}: {video}")
        print(f"  {self.t('upload.name')}: {title}")
        print(f"  {self.t('upload.privacy')}: {privacy}")
        if publish_at:
            print(f"  {self.t('upload.publish')}: {publish_at}")
        print("=" * 62)
        if not confirm(self.t("upload.confirm"), default_yes=True):
            print(self.t("common.cancel"))
            return

        if not self.client_secret.exists():
            print(f"\n  {self.t('errors.no_client_secret')}")
            yt.open_google_panel()
            return

        print(self.t("upload.starting"))
        try:
            youtube = self.service()
            media = MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True)
            request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
            response = yt.resumable_upload(request, media.size(), label=self.t("upload.progress"))
        except HttpError as exc:
            if exc.resp.status in (401, 403) and "invalid" in str(exc).lower():
                if self.handle_expired():
                    return self.action_upload()
            print(f"  {self.t('common.error')}: {exc}")
            return
        except Exception as exc:  # noqa: BLE001
            if yt.is_invalid_grant(exc) and self.handle_expired():
                return self.action_upload()
            print(f"  {self.t('common.error')}: {exc}")
            return

        video_id = response["id"]
        print(self.t("upload.done"))
        print(self.t("upload.video_id", id=video_id))
        print(f"  https://youtu.be/{video_id}")

        if thumb_raw:
            thumb = Path(thumb_raw).expanduser()
            if thumb.is_file():
                try:
                    youtube.thumbnails().set(
                        videoId=video_id, media_body=MediaFileUpload(str(thumb))
                    ).execute()
                    print(self.t("upload.thumb_ok"))
                except HttpError:
                    print(self.t("upload.thumb_fail"))
            else:
                print(f"  {self.t('common.not_found')}: {thumb}")

        if playlist:
            try:
                youtube.playlistItems().insert(
                    part="snippet",
                    body={"snippet": {
                        "playlistId": playlist,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }},
                ).execute()
                print(self.t("upload.playlist_ok", id=playlist))
            except HttpError:
                print(self.t("upload.playlist_fail"))

    def action_download(self) -> None:
        try:
            import yt_dlp
        except ImportError:
            print("yt-dlp no está instalado.")
            return

        print(f"\n== {self.t('download.title')} ==")
        url = ask(self.t("download.url"), required=True).strip().strip("'\"")
        kind = ask_choice(self.t("download.kind"), [
            ("1", self.t("download.kind_video")),
            ("2", self.t("download.kind_audio")),
            ("3", self.t("download.kind_subs")),
        ], default="1")
        quality = ask(self.t("download.quality"), default="best")
        out_dir = Path(ask(self.t("download.output"), default=str(default_download_dir()))).expanduser()

        opts: dict = {
            "outtmpl": str(out_dir / "%(title).150B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "noprogress": True,
            "retries": 5,
            "progress_hooks": [self._download_hook],
        }
        if kind == "2":
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        else:
            opts["format"] = self._quality_format(quality)
            opts["merge_output_format"] = "mp4"
        if kind == "3":
            opts["writesubtitles"] = True
            opts["writeautomaticsub"] = True
            opts["subtitleslangs"] = ["es.*", "en.*"]
            opts["subtitlesformat"] = "srt/vtt/best"
        if ffmpeg_path() and not shutil.which("ffmpeg"):
            opts["ffmpeg_location"] = ffmpeg_path()

        out_dir.mkdir(parents=True, exist_ok=True)
        started = time.time()
        print(self.t("download.starting"))
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
        except yt_dlp.utils.DownloadError as exc:
            print(f"  {self.t('common.error')}: {exc}")
            return
        print(self.t("download.done"))
        new_files = sorted(
            (p for p in out_dir.iterdir() if p.is_file() and p.stat().st_mtime >= started - 5),
            key=lambda p: p.stat().st_mtime,
        )
        if new_files:
            print(self.t("download.folder", path=out_dir))
            for path in new_files:
                print(f"  - {path.name}")

    @staticmethod
    def _quality_format(quality: str) -> str:
        if quality in {"best", "max"}:
            return "bestvideo*+bestaudio/best"
        digits = "".join(ch for ch in quality if ch.isdigit())
        if not digits:
            return "bestvideo*+bestaudio/best"
        return f"bestvideo[height<={digits}]+bestaudio/best[height<={digits}]"

    @staticmethod
    def _download_hook(data: dict) -> None:
        if data.get("status") == "downloading":
            pct = (data.get("_percent_str") or "").strip()
            speed = (data.get("_speed_str") or "").strip()
            eta = (data.get("_eta_str") or "").strip()
            if sys.stdout.isatty():
                print(f"\r  {pct:>8}  {speed:>12}  ETA {eta:>9}", end="", flush=True)
        elif data.get("status") == "finished":
            if sys.stdout.isatty():
                print()
            print(f"  {data.get('filename')}")

    def action_list(self) -> None:
        print(f"\n== {self.t('list.title')} ==")
        if not self.client_secret.exists():
            print(f"  {self.t('errors.no_client_secret')}")
            yt.open_google_panel()
            return
        try:
            youtube = self.service()
            channels = youtube.channels().list(part="contentDetails", mine=True).execute()
            items = channels.get("items", [])
            if not items:
                print(self.t("errors.no_channel"))
                return
            uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
            resp = youtube.playlistItems().list(
                part="snippet", playlistId=uploads, maxResults=50
            ).execute()
        except Exception as exc:  # noqa: BLE001
            if yt.is_invalid_grant(exc) and self.handle_expired():
                return self.action_list()
            print(f"  {self.t('common.error')}: {exc}")
            return

        rows = resp.get("items", [])
        if not rows:
            print(self.t("list.empty"))
            return
        print(self.t("list.header"))
        for item in rows:
            sn = item["snippet"]
            print(f"  {sn['publishedAt'][:10]}  {sn['resourceId']['videoId']}  {sn['title']}")

    def action_deps(self) -> None:
        check_dependencies(self.ui, interactive=True)

    def action_google(self) -> None:
        print(f"\n== {self.t('google.title')} ==")
        print(self.t("google.opening"))
        webbrowser.open(yt.GOOGLE_PANEL_URL)
        print(f"  {yt.GOOGLE_PANEL_URL}")

    def action_language(self) -> None:
        choice = ask_choice(self.t("lang.title"), [
            ("1", "Español"), ("2", "English"), ("3", "Asturianu"),
        ], default={"es": "1", "en": "2", "ast": "3"}.get(self.lang, "1"))
        lang = {"1": "es", "2": "en", "3": "ast"}[choice]
        cfg = load_config()
        cfg["language"] = lang
        save_config(cfg)
        self.lang = lang
        self.ui = I18n(lang)
        print(self.t("common.done"))

    def action_docs(self) -> None:
        candidates = [
            Path.home() / "Documentos" / "YouTubeTool" / "docs",
            Path.home() / "Documents" / "YouTubeTool" / "docs",
            BASE_DIR / "docs",
        ]
        target = next((p for p in candidates if p.is_dir()), None)
        if not target:
            print(f"  {self.t('common.not_found')}: docs")
            return
        print(f"  {target}")
        if IS_WINDOWS:
            os.startfile(target)  # type: ignore[attr-defined]
        elif SYSTEM == "Darwin":
            subprocess.run(["open", str(target)])
        else:
            subprocess.run(["xdg-open", str(target)])


def main() -> None:
    try:
        App().run()
    except KeyboardInterrupt:
        print("\nCancelado.")
        raise SystemExit(130)


if __name__ == "__main__":
    main()
