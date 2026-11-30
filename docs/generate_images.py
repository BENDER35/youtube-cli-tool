#!/usr/bin/env python3
"""Genera las ilustraciones didácticas (ES/EN/AST) del tutorial DOCX."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "img"

W, H = 1440, 900
BG = (241, 243, 244)
CARD = (255, 255, 255)
INK = (32, 33, 36)
MUTED = (95, 99, 104)
BORDER = (218, 220, 224)
BLUE = (26, 115, 232)
BLUE_DARK = (23, 78, 166)
GREEN = (24, 128, 56)
RED = (217, 48, 37)
YELLOW = (249, 171, 0)
TERM_BG = (30, 31, 34)
TERM_INK = (232, 234, 237)
TERM_GREEN = (87, 227, 137)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    key = ("mono" if mono else "bold" if bold else "reg", size)
    if key not in _fonts:
        path = FONT_MONO if mono else FONT_BOLD if bold else FONT_REG
        try:
            _fonts[key] = ImageFont.truetype(path, size)
        except OSError:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def text(draw, xy, value, size=22, bold=False, fill=INK, mono=False, anchor=None):
    draw.text(xy, value, font=font(size, bold, mono), fill=fill, anchor=anchor)


def wrap(draw, value: str, fnt, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in value.split("\n"):
        words = paragraph.split()
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if draw.textlength(candidate, font=fnt) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        lines.append(current)
    return lines


def paragraph(draw, x, y, value, max_width, size=21, fill=INK, bold=False, leading=1.35):
    fnt = font(size, bold)
    for line in wrap(draw, value, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(size * leading)
    return y


def window(draw, title, sidebar=False):
    draw.rounded_rectangle((40, 36, W - 40, H - 36), radius=18, fill=CARD, outline=BORDER, width=2)
    draw.rounded_rectangle((40, 36, W - 40, 86), radius=18, fill=(248, 249, 250))
    draw.rectangle((40, 66, W - 40, 86), fill=(248, 249, 250))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse((66 + i * 26, 52, 80 + i * 26, 66), fill=color)
    text(draw, (W / 2, 61), title, 20, False, MUTED, anchor="mm")
    if sidebar:
        draw.rectangle((40, 86, 330, H - 36), fill=(248, 249, 250))
        draw.line((330, 86, 330, H - 36), fill=BORDER, width=2)
    return 112 if not sidebar else 112


def badge(draw, number, x=70, y=104):
    draw.ellipse((x, y, x + 46, y + 46), fill=BLUE)
    text(draw, (x + 23, y + 23), str(number), 24, True, CARD, anchor="mm")


def button(draw, x, y, w, h, label, primary=True, size=20):
    fill = BLUE if primary else CARD
    fg = CARD if primary else BLUE
    draw.rounded_rectangle((x, y, x + w, y + h), radius=8, fill=fill, outline=BLUE, width=2)
    text(draw, (x + w / 2, y + h / 2), label, size, True, fg, anchor="mm")


def field(draw, x, y, w, label, value, size=20):
    text(draw, (x, y), label, size - 2, False, MUTED)
    draw.rounded_rectangle((x, y + 32, x + w, y + 84), radius=6, fill=CARD, outline=BORDER, width=2)
    text(draw, (x + 16, y + 58), value, size, False, INK, anchor="lm")


def chip(draw, x, y, label, size=18, fill=(232, 240, 254), fg=BLUE_DARK):
    w = draw.textlength(label, font=font(size)) + 34
    draw.rounded_rectangle((x, y, x + w, y + 40), radius=20, fill=fill)
    text(draw, (x + w / 2, y + 20), label, size, False, fg, anchor="mm")
    return x + w + 12


def header(draw, title, subtitle=""):
    draw.rectangle((40, 86, W - 40, 178), fill=CARD)
    draw.line((40, 178, W - 40, 178), fill=BORDER, width=2)
    text(draw, (76, 118), "Google Cloud", 24, True, MUTED)
    draw.rounded_rectangle((270, 108, 830, 160), radius=26, fill=BG)
    text(draw, (296, 134), "Buscar recursos, servicios y documentación", 18, False, MUTED, anchor="lm")
    draw.ellipse((1250, 112, 1300, 162), fill=(232, 240, 254))
    text(draw, (1275, 137), "B", 22, True, BLUE, anchor="mm")
    if title:
        text(draw, (76, 205), title, 34, True, INK)
    if subtitle:
        text(draw, (76, 252), subtitle, 20, False, MUTED)


def watermark(draw, lang):
    labels = {"es": "Ilustración didáctica", "en": "Educational illustration", "ast": "Ilustración didáutica"}
    text(draw, (W - 70, H - 58), labels[lang], 16, False, (170, 175, 180), anchor="rm")


def save(image, lang, name):
    folder = OUT / lang
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / name, "PNG", optimize=True)
    print(f"  {folder / name}")


# --------------------------------------------------------------------------- #
# Textos de las ilustraciones
# --------------------------------------------------------------------------- #
TXT = {
    "es": {
        "flow_title": "Configuración en 8 pasos",
        "flow": ["Cuenta de Google", "Proyecto en Google Cloud", "YouTube Data API v3",
                 "Pantalla de consentimiento", "Credenciales OAuth", "client_secret.json",
                 "Autorizar cuenta", "Subir vídeo"],
        "project_win": "Google Cloud — Nuevo proyecto",
        "project_title": "Nuevo proyecto",
        "project_field": "Nombre del proyecto",
        "project_note": "Puedes cambiar el identificador. No se puede cambiar después.",
        "create": "Crear",
        "cancel": "Cancelar",
        "api_title": "Biblioteca de APIs",
        "api_search": "YouTube Data API v3",
        "api_desc": "Sube vídeos, gestiona listas y consulta los datos de tu canal.",
        "enable": "Habilitar",
        "enabled": "API habilitada",
        "consent_title": "Pantalla de consentimiento de OAuth",
        "consent_user": "Tipo de usuario: Externo",
        "app_name": "Nombre de la aplicación",
        "support": "Correo de asistencia",
        "test_users": "Usuarios de prueba",
        "test_mail": "tu-cuenta@gmail.com",
        "save": "Guardar",
        "testing": "Testing",
        "cred_title": "Credenciales",
        "create_cred": "Crear credenciales",
        "oauth_client": "ID de cliente de OAuth",
        "desktop": "Aplicación de escritorio",
        "download": "Descargar JSON",
        "secret_file": "client_secret.json",
        "auth_title": "Autorización",
        "cmd": "./yt auth",
        "browser": "Elige una cuenta",
        "allow": "Permitir",
        "consent_text": "YouTube Toolkit quiere acceder a tu cuenta de Google",
        "auth_ok": "Autorización correcta.",
        "channel": "Canal: Mi Canal de Pruebas",
        "menu_title": "YouTube Toolkit — Menú principal",
        "menu": ["1) Subir un vídeo a YouTube", "2) Descargar vídeo, audio o subtítulos",
                 "3) Ver los vídeos de mi canal", "4) Autorizar / renovar cuenta de Google",
                 "5) Comprobar e instalar dependencias", "6) Abrir panel de Google",
                 "7) Cambiar idioma   8) Documentación", "9) Salir"],
        "upload_title": "YouTube Toolkit — Subir un vídeo",
        "upload_lines": ["Ruta del vídeo: mi_video.mp4", "Título: Mi primer vídeo",
                         "Privacidad: 3) Privado", "Miniatura: portada.jpg",
                         "Resumen de la subida", "Subiendo: 100%  (245 MB / 245 MB)",
                         "Vídeo subido: https://youtu.be/abc123"],
    },
    "en": {
        "flow_title": "Setup in 8 steps",
        "flow": ["Google account", "Google Cloud project", "YouTube Data API v3",
                 "OAuth consent screen", "OAuth credentials", "client_secret.json",
                 "Authorise account", "Upload video"],
        "project_win": "Google Cloud — New project",
        "project_title": "New project",
        "project_field": "Project name",
        "project_note": "You can change the ID. It cannot be changed later.",
        "create": "Create",
        "cancel": "Cancel",
        "api_title": "API Library",
        "api_search": "YouTube Data API v3",
        "api_desc": "Upload videos, manage playlists and read your channel data.",
        "enable": "Enable",
        "enabled": "API enabled",
        "consent_title": "OAuth consent screen",
        "consent_user": "User type: External",
        "app_name": "App name",
        "support": "Support email",
        "test_users": "Test users",
        "test_mail": "your-account@gmail.com",
        "save": "Save",
        "testing": "Testing",
        "cred_title": "Credentials",
        "create_cred": "Create credentials",
        "oauth_client": "OAuth client ID",
        "desktop": "Desktop app",
        "download": "Download JSON",
        "secret_file": "client_secret.json",
        "auth_title": "Authorisation",
        "cmd": "./yt auth",
        "browser": "Choose an account",
        "allow": "Allow",
        "consent_text": "YouTube Toolkit wants to access your Google account",
        "auth_ok": "Authorisation successful.",
        "channel": "Channel: My Test Channel",
        "menu_title": "YouTube Toolkit — Main menu",
        "menu": ["1) Upload a video to YouTube", "2) Download video, audio or subtitles",
                 "3) List the videos on my channel", "4) Authorise / renew Google account",
                 "5) Check and install dependencies", "6) Open the Google panel",
                 "7) Change language   8) Documentation", "9) Exit"],
        "upload_title": "YouTube Toolkit — Upload a video",
        "upload_lines": ["Video path: my_video.mp4", "Title: My first video",
                         "Privacy: 3) Private", "Thumbnail: cover.jpg",
                         "Upload summary", "Uploading: 100%  (245 MB / 245 MB)",
                         "Video uploaded: https://youtu.be/abc123"],
    },
    "ast": {
        "flow_title": "Configuración en 8 pasos",
        "flow": ["Cuenta de Google", "Proyeutu en Google Cloud", "YouTube Data API v3",
                 "Pantalla de consentimientu", "Credenciales OAuth", "client_secret.json",
                 "Autorizar cuenta", "Xubir vídeu"],
        "project_win": "Google Cloud — Proyeutu nuevu",
        "project_title": "Proyeutu nuevu",
        "project_field": "Nome del proyeutu",
        "project_note": "Pues cambiar l'identificador. Nun se pue cambiar dempués.",
        "create": "Crear",
        "cancel": "Cancelar",
        "api_title": "Biblioteca d'APIs",
        "api_search": "YouTube Data API v3",
        "api_desc": "Xubi vídeos, xestiona llistes y consulta los datos del to canal.",
        "enable": "Habilitar",
        "enabled": "API habilitada",
        "consent_title": "Pantalla de consentimientu de OAuth",
        "consent_user": "Tipu d'usuariu: Externo",
        "app_name": "Nome de l'aplicación",
        "support": "Corréu d'asistencia",
        "test_users": "Usuarios de prueba",
        "test_mail": "tu-cuenta@gmail.com",
        "save": "Guardar",
        "testing": "Testing",
        "cred_title": "Credenciales",
        "create_cred": "Crear credenciales",
        "oauth_client": "ID de cliente de OAuth",
        "desktop": "Aplicación d'escritoriu",
        "download": "Descargar JSON",
        "secret_file": "client_secret.json",
        "auth_title": "Autorización",
        "cmd": "./yt auth",
        "browser": "Escueye una cuenta",
        "allow": "Permitir",
        "consent_text": "YouTube Toolkit quier acceder a la to cuenta de Google",
        "auth_ok": "Autorización correuta.",
        "channel": "Canal: El mio Canal de Pruebes",
        "menu_title": "YouTube Toolkit — Menú principal",
        "menu": ["1) Xubir un vídeu a YouTube", "2) Descargar vídeu, audiu o subtítulos",
                 "3) Ver los vídeos del mio canal", "4) Autorizar / anovar la cuenta de Google",
                 "5) Comprobar ya instalar dependencies", "6) Abrir panel de Google",
                 "7) Camudar idioma   8) Documentación", "9) Salir"],
        "upload_title": "YouTube Toolkit — Xubir un vídeu",
        "upload_lines": ["Ruta del vídeu: mi_video.mp4", "Títulu: El mio primer vídeu",
                         "Privacidá: 3) Priváu", "Miniatura: portada.jpg",
                         "Resume de la xubida", "Xubiendo: 100%  (245 MB / 245 MB)",
                         "Vídeu xubíu: https://youtu.be/abc123"],
    },
}


# --------------------------------------------------------------------------- #
# Ilustraciones
# --------------------------------------------------------------------------- #
def draw_flow(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    text(draw, (W / 2, 90), t["flow_title"], 40, True, INK, anchor="mm")
    text(draw, (W / 2, 138), "console.cloud.google.com  →  client_secret.json  →  ./yt auth", 22, False, MUTED, anchor="mm")

    cols, rows = 4, 2
    box_w, box_h = 290, 150
    gap_x = (W - 160 - cols * box_w) / (cols - 1)
    gap_y = 170
    start_y = 220
    positions = []
    for index, label in enumerate(t["flow"]):
        row, col = divmod(index, cols)
        x = 80 + col * (box_w + gap_x)
        y = start_y + row * (box_h + gap_y)
        positions.append((x, y))
        draw.rounded_rectangle((x, y, x + box_w, y + box_h), radius=16, fill=CARD, outline=BLUE, width=3)
        draw.ellipse((x + 18, y + 16, x + 58, y + 56), fill=BLUE)
        text(draw, (x + 38, y + 36), str(index + 1), 22, True, CARD, anchor="mm")
        lines = wrap(draw, label, font(21, True), box_w - 44)
        total = len(lines) * 30
        ty = y + box_h / 2 - total / 2 + 14
        for line in lines:
            text(draw, (x + box_w / 2, ty), line, 21, True, INK, anchor="ma")
            ty += 30

    for index in range(7):
        x, y = positions[index]
        nx, ny = positions[index + 1]
        if index == 3:
            x1, y1 = x + box_w / 2, y + box_h
            x2, y2 = nx + box_w / 2, ny
        else:
            x1, y1 = x + box_w, y + box_h / 2
            x2, y2 = nx, ny + box_h / 2
        draw.line((x1, y1, x2, y2), fill=BLUE, width=4)
        angle = 0 if abs(y2 - y1) < 5 else 90
        if angle == 0:
            draw.polygon([(x2, y2), (x2 - 14, y2 - 8), (x2 - 14, y2 + 8)], fill=BLUE)
        else:
            draw.polygon([(x2, y2), (x2 - 8, y2 - 14), (x2 + 8, y2 - 14)], fill=BLUE)

    text(draw, (W / 2, H - 150), t["flow"][-1], 24, True, GREEN, anchor="mm")
    watermark(draw, lang)
    save(image, lang, "01_flow.png")


def draw_project(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, t["project_win"])
    header(draw, "")
    overlay = Image.new("RGBA", image.size, (32, 33, 36, 120))
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((410, 250, 1030, 700), radius=16, fill=CARD)
    text(draw, (450, 292), t["project_title"], 32, True, INK)
    text(draw, (450, 350), t["project_field"], 18, False, MUTED)
    draw.rounded_rectangle((450, 384, 990, 444), radius=6, fill=CARD, outline=BORDER, width=2)
    text(draw, (470, 414), "youtube-toolkit", 22, False, INK, anchor="lm")
    draw.rounded_rectangle((450, 470, 990, 530), radius=6, fill=(248, 249, 250), outline=BORDER, width=2)
    text(draw, (470, 500), "youtube-toolkit-482113", 19, False, MUTED, anchor="lm")
    paragraph(draw, 450, 552, t["project_note"], 540, 17, MUTED)
    button(draw, 700, 620, 130, 50, t["cancel"], primary=False)
    button(draw, 850, 620, 140, 50, t["create"])
    badge(draw, 2)
    watermark(draw, lang)
    save(image, lang, "02_project.png")


def draw_api(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, "Google Cloud — " + t["api_title"], sidebar=True)
    header(draw, t["api_title"])
    draw.rounded_rectangle((380, 230, 1080, 300), radius=32, fill=CARD, outline=BORDER, width=2)
    text(draw, (412, 265), t["api_search"], 22, False, INK, anchor="lm")
    draw.ellipse((410, 345, 506, 441), fill=(255, 235, 235))
    draw.polygon([(444, 370), (444, 416), (486, 393)], fill=RED)
    text(draw, (540, 370), "YouTube Data API v3", 30, True, INK)
    paragraph(draw, 540, 414, t["api_desc"], 600, 20, MUTED)
    button(draw, 540, 490, 170, 54, t["enable"])
    chip(draw, 740, 497, t["enabled"], 18, (230, 244, 234), GREEN)
    draw.line((380, 600, 1320, 600), fill=BORDER, width=2)
    text(draw, (380, 635), "Cuota: 10 000 unidades/día", 20, False, MUTED)
    badge(draw, 3)
    watermark(draw, lang)
    save(image, lang, "03_api.png")


def draw_consent(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, "Google Cloud — " + t["consent_title"], sidebar=True)
    header(draw, t["consent_title"])
    chip(draw, 1100, 205, t["testing"], 18, (254, 247, 224), (176, 120, 0))
    text(draw, (380, 250), t["consent_user"], 21, False, INK)
    field(draw, 380, 290, 940, t["app_name"], "YouTube Toolkit")
    field(draw, 380, 410, 460, t["support"], "tu-cuenta@gmail.com")
    field(draw, 860, 410, 460, "Developer contact", "tu-cuenta@gmail.com")
    text(draw, (380, 530), t["test_users"], 21, True, INK)
    draw.rounded_rectangle((380, 570, 1320, 660), radius=8, fill=(248, 249, 250), outline=BORDER, width=2)
    chip(draw, 400, 595, t["test_mail"], 19)
    text(draw, (400, 685), "+ " + t["test_users"], 18, False, BLUE)
    button(draw, 1140, 720, 180, 52, t["save"])
    badge(draw, 4)
    watermark(draw, lang)
    save(image, lang, "04_consent.png")


def draw_credentials(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, "Google Cloud — " + t["cred_title"], sidebar=True)
    header(draw, t["cred_title"])
    button(draw, 1020, 215, 300, 54, "+ " + t["create_cred"])
    draw.rounded_rectangle((1020, 280, 1320, 390), radius=10, fill=CARD, outline=BORDER, width=2)
    text(draw, (1044, 310), t["oauth_client"], 19, False, INK)
    text(draw, (1044, 345), t["desktop"], 18, False, MUTED)
    draw.rounded_rectangle((380, 300, 980, 700), radius=14, fill=CARD, outline=BORDER, width=2)
    text(draw, (420, 340), t["oauth_client"], 26, True, INK)
    text(draw, (420, 400), "Application type", 18, False, MUTED)
    draw.rounded_rectangle((420, 432, 940, 492), radius=6, fill=CARD, outline=BLUE, width=2)
    text(draw, (444, 462), t["desktop"], 21, False, INK, anchor="lm")
    text(draw, (420, 520), "Name", 18, False, MUTED)
    draw.rounded_rectangle((420, 552, 940, 612), radius=6, fill=CARD, outline=BORDER, width=2)
    text(draw, (444, 582), "YouTube Toolkit", 21, False, INK, anchor="lm")
    button(draw, 760, 636, 140, 48, t["cancel"], primary=False)
    button(draw, 915, 636, 160, 48, t["create"] if "create" in t else t["save"])
    draw.rounded_rectangle((1000, 470, 1320, 620), radius=12, fill=(232, 240, 254))
    text(draw, (1030, 500), t["secret_file"], 20, True, BLUE_DARK)
    text(draw, (1030, 540), t["download"], 19, False, BLUE_DARK)
    draw.rounded_rectangle((1030, 575, 1120, 585), radius=5, fill=BLUE)
    badge(draw, 5)
    watermark(draw, lang)
    save(image, lang, "05_credentials.png")


def terminal(draw, x, y, w, h, title, lines, prompt_lines=()):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=TERM_BG)
    draw.rounded_rectangle((x, y, x + w, y + 40), radius=14, fill=(45, 46, 50))
    draw.rectangle((x, y + 20, x + w, y + 40), fill=(45, 46, 50))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse((x + 16 + i * 22, y + 13, x + 28 + i * 22, y + 27), fill=color)
    text(draw, (x + w / 2, y + 20), title, 17, False, (180, 182, 186), anchor="mm")
    yy = y + 66
    for line in lines:
        color = TERM_GREEN if line.startswith("$") else TERM_INK
        draw.text((x + 24, yy), line, font=font(18, False, mono=True), fill=color)
        yy += 32
    return yy


def draw_auth(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, t["auth_title"])
    terminal(draw, 70, 130, 640, 680, "Terminal", [
        "$ " + t["cmd"], "Abriendo el navegador..." if lang != "en" else "Opening the browser...",
        "", t["auth_ok"], t["channel"],
    ])
    bx, by, bw, bh = 760, 130, 610, 680
    draw.rounded_rectangle((bx, by, bx + bw, by + bh), radius=14, fill=CARD, outline=BORDER, width=2)
    draw.rounded_rectangle((bx, by, bx + bw, by + 60), radius=14, fill=(248, 249, 250))
    draw.rectangle((bx, by + 30, bx + bw, by + 60), fill=(248, 249, 250))
    draw.rounded_rectangle((bx + 20, by + 14, bx + bw - 20, by + 46), radius=16, fill=BG)
    text(draw, (bx + 40, by + 30), "accounts.google.com", 16, False, MUTED, anchor="lm")
    text(draw, (bx + 40, by + 100), t["browser"], 30, True, INK)
    draw.rounded_rectangle((bx + 40, by + 160, bx + bw - 40, by + 250), radius=10, fill=CARD, outline=BORDER, width=2)
    draw.ellipse((bx + 60, by + 178, bx + 112, by + 230), fill=(232, 240, 254))
    text(draw, (bx + 86, by + 204), "B", 26, True, BLUE, anchor="mm")
    text(draw, (bx + 130, by + 190), t["test_mail"], 19, False, INK)
    text(draw, (bx + 130, by + 218), "Google", 16, False, MUTED)
    paragraph(draw, bx + 40, by + 300, t["consent_text"], bw - 90, 22, INK)
    draw.rounded_rectangle((bx + 40, by + 390, bx + bw - 40, by + 470), radius=10, fill=(248, 249, 250))
    text(draw, (bx + 64, by + 430), "youtube.upload   •   youtube.readonly", 17, False, MUTED, anchor="lm")
    button(draw, bx + 40, by + 520, 160, 54, t["allow"])
    button(draw, bx + 220, by + 520, 140, 54, "Cancelar" if lang != "en" else "Cancel", primary=False)
    badge(draw, 6)
    watermark(draw, lang)
    save(image, lang, "06_auth.png")


def draw_menu(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, t["menu_title"])
    terminal(draw, 90, 130, 1260, 690, t["menu_title"], [""] )
    y = 180
    draw.rounded_rectangle((120, 175, 1320, 235), radius=8, fill=(45, 46, 50))
    text(draw, (145, 205), t["menu_title"] + "  v1.0.0", 20, True, TERM_GREEN, anchor="lm")
    for i, line in enumerate(t["menu"]):
        if i % 2 == 0:
            draw.rectangle((120, y + 45, 1320, y + 85), fill=(37, 38, 42))
        text(draw, (150, y + 63), line, 21, False, TERM_INK, mono=True, anchor="lm")
        y += 52
    text(draw, (150, 640), "> 1", 21, False, TERM_GREEN, mono=True)
    badge(draw, 7)
    watermark(draw, lang)
    save(image, lang, "07_menu.png")


def draw_upload(lang):
    t = TXT[lang]
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    window(draw, t["upload_title"])
    lines = ["$ ./yt upload mi_video.mp4", ""] + t["upload_lines"]
    terminal(draw, 100, 130, 1240, 700, t["upload_title"], lines)
    badge(draw, 8)
    watermark(draw, lang)
    save(image, lang, "08_upload.png")


def main() -> int:
    for lang in ("es", "en", "ast"):
        print(f"Ilustraciones [{lang}]")
        draw_flow(lang)
        draw_project(lang)
        draw_api(lang)
        draw_consent(lang)
        draw_credentials(lang)
        draw_auth(lang)
        draw_menu(lang)
        draw_upload(lang)
    return 0


if __name__ == "__main__":
    sys.exit(main())
