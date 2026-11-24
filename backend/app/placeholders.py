"""Pembuat gambar placeholder untuk data seed (agar semua produk punya foto saat pengembangan).
Gambar asli kamu tinggal menggantinya lewat panel admin."""
from PIL import Image, ImageDraw, ImageFont

from .images import SLOT_LABELS

W, H = 1600, 1200
BG = "#EFEDE8"
HEX = {"hitam": "#1B1B1B", "tortoise": "#8A4F24", "emas": "#C9A24B", "perak": "#A9AEB3", "cokelat": "#5A3E2B", "transparan": "#8FA9AD"}


def _lens(d: ImageDraw.ImageDraw, shape: str, cx: float, cy: float, s: float, color: str, w: int, mirror: int):
    """Satu lensa; mirror = +1 (kiri) / -1 (kanan) agar bentuk asimetris tetap simetris."""
    def P(pts):
        return [(cx + mirror * x * s, cy + y * s) for x, y in pts]
    if shape == "round":
        d.ellipse([cx - 190 * s, cy - 190 * s, cx + 190 * s, cy + 190 * s], outline=color, width=w)
    elif shape == "square":
        d.rounded_rectangle([cx - 185 * s, cy - 180 * s, cx + 185 * s, cy + 180 * s], 40 * s, outline=color, width=w)
    elif shape == "rectangle":
        d.rounded_rectangle([cx - 205 * s, cy - 135 * s, cx + 205 * s, cy + 135 * s], 30 * s, outline=color, width=w)
    elif shape == "cat-eye":
        d.polygon(P([(-200, -60), (-110, -150), (190, -125), (170, 90), (60, 160), (-120, 130), (-205, 50)]), outline=color, width=w)
    elif shape == "aviator":
        d.polygon(P([(-200, -120), (190, -130), (200, 20), (110, 150), (-30, 170), (-170, 90), (-210, -30)]), outline=color, width=w)
    else:  # geometric (heksagon)
        d.polygon(P([(-110, -170), (110, -170), (200, 0), (110, 170), (-110, 170), (-200, 0)]), outline=color, width=w)


def _glasses(d, shape, cx, cy, s, color):
    w = max(6, int(16 * s))
    gap = 250 * s
    _lens(d, shape, cx - gap, cy, s, color, w, 1)
    _lens(d, shape, cx + gap, cy, s, color, w, -1)
    d.arc([cx - 70 * s, cy - 110 * s, cx + 70 * s, cy + 20 * s], 200, 340, fill=color, width=w)  # bridge
    d.line([cx - gap - 200 * s, cy - 60 * s, cx - gap - 330 * s, cy - 40 * s], fill=color, width=w)  # tangkai
    d.line([cx + gap + 200 * s, cy - 60 * s, cx + gap + 330 * s, cy - 40 * s], fill=color, width=w)


def make_placeholder(name: str, shape: str, color_key: str, slot: str) -> Image.Image:
    color = HEX.get(color_key, "#555555")
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    if slot == "front":
        _glasses(d, shape, W / 2, H / 2 - 40, 1.35, color)
    elif slot == "side":  # tampak samping: tepi lensa + tangkai panjang
        d.ellipse([430, 380, 520, 740], outline=color, width=18)
        d.line([505, 470, 1250, 500], fill=color, width=18)
        d.line([1250, 500, 1340, 660], fill=color, width=18)
    elif slot == "worn":  # siluet wajah sederhana + kacamata
        d.ellipse([W / 2 - 280, 170, W / 2 + 280, 900], fill="#DCC7B2")
        d.pieslice([W / 2 - 300, 130, W / 2 + 300, 700], 180, 360, fill="#3A2E27")
        d.rectangle([W / 2 - 110, 860, W / 2 + 110, 1100], fill="#DCC7B2")
        _glasses(d, shape, W / 2, 520, 0.5, color)
    else:  # detail: pembesaran area jembatan hidung
        _glasses(d, shape, W / 2, H / 2 + 80, 2.1, color)
    try:
        font = ImageFont.load_default(size=34)
    except TypeError:  # Pillow lama
        font = ImageFont.load_default()
    d.text((60, H - 90), f"{name.replace(chr(8211), '-')}  |  {SLOT_LABELS[slot]}  |  placeholder", fill="#8C877E", font=font)
    return img
