"""Penyimpanan foto produk: validasi, normalisasi, dan penulisan file.

Aturan:
- 4 slot per produk (satu foto per slot): front, side, worn, detail -> maksimal 4 foto per produk.
- Format JPEG/PNG/WebP (dicek dari ISI file, bukan dari ekstensi), maksimal 5 MB, resolusi minimum dari .env.
- Foto dinormalisasi: EXIF dibuang (privasi), orientasi diluruskan, sisi terpanjang <= 2000 px, disimpan JPEG.
- Setiap foto punya versi kecil (thumbnail 640 px) untuk kartu/daftar.
- File ada di disk: UPLOAD_DIR/products/<id_produk>/<slot>-<token>.jpg. Database hanya menyimpan path-nya.
"""
import io
import os
import secrets
import shutil
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

SLOTS = ["front", "side", "worn", "detail"]  # urutan tampil di frontend
SLOT_LABELS = {"front": "Tampak depan", "side": "Samping bridge", "worn": "Saat dipakai", "detail": "Detail material"}

MAX_BYTES = 5 * 1024 * 1024
MAX_EDGE = 2000
THUMB_EDGE = 640
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = 60_000_000  # tolak "decompression bomb"


def upload_dir() -> Path:
    return Path(os.getenv("UPLOAD_DIR", "uploads")).resolve()


def min_size() -> tuple[int, int]:
    return int(os.getenv("IMAGE_MIN_WIDTH", "1200")), int(os.getenv("IMAGE_MIN_HEIGHT", "900"))


class ImageError(Exception):
    def __init__(self, message: str, status: int = 422):
        super().__init__(message)
        self.status = status


def _decode(raw: bytes) -> Image.Image:
    """Dekode + cek ukuran berkas & format dari ISI file; hasilnya RGB dengan orientasi EXIF sudah diluruskan."""
    if len(raw) > MAX_BYTES:
        raise ImageError(f"Ukuran foto melebihi {MAX_BYTES // 1024 // 1024} MB.", 413)
    try:
        img = Image.open(io.BytesIO(raw))
        fmt = img.format
        img.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ImageError("File bukan gambar yang valid.")
    if fmt not in ALLOWED_FORMATS:
        raise ImageError("Format tidak didukung. Gunakan JPG, PNG, atau WebP.")
    return ImageOps.exif_transpose(img).convert("RGB")


def process_upload(raw: bytes) -> Image.Image:
    """Validasi foto PRODUK (admin); kembalikan gambar yang sudah dinormalisasi."""
    img = _decode(raw)
    min_w, min_h = min_size()
    if img.width < min_w or img.height < min_h:
        raise ImageError(f"Resolusi terlalu kecil ({img.width}×{img.height}). Minimal {min_w}×{min_h} px.")
    img.thumbnail((MAX_EDGE, MAX_EDGE))
    return img


USER_MIN_EDGE = 480   # sisi terpendek foto wajah
USER_MAX_EDGE = 1280  # diperkecil agar analisis cepat


def process_user_photo(raw: bytes) -> Image.Image:
    """Validasi foto WAJAH pengguna. Hanya diproses di memori, tidak pernah ditulis ke disk (FR-15)."""
    img = _decode(raw)
    if min(img.size) < USER_MIN_EDGE:
        raise ImageError(f"Resolusi foto terlalu kecil ({img.width}×{img.height}). Minimal {USER_MIN_EDGE}px pada sisi terpendek.")
    img.thumbnail((USER_MAX_EDGE, USER_MAX_EDGE))
    return img


def store_image(product_id: int, slot: str, img: Image.Image) -> tuple[str, str, int, int]:
    """Tulis foto + thumbnail. Kembalikan (path, thumb_path, lebar, tinggi); path relatif terhadap UPLOAD_DIR."""
    token = secrets.token_hex(4)  # nama unik -> tidak kena cache peramban saat foto diganti
    rel = f"products/{product_id}/{slot}-{token}.jpg"
    rel_thumb = f"products/{product_id}/{slot}-{token}-sm.jpg"
    folder = upload_dir() / "products" / str(product_id)
    folder.mkdir(parents=True, exist_ok=True)
    img.save(upload_dir() / rel, "JPEG", quality=85, optimize=True)
    small = img.copy()
    small.thumbnail((THUMB_EDGE, THUMB_EDGE))
    small.save(upload_dir() / rel_thumb, "JPEG", quality=80, optimize=True)
    return rel, rel_thumb, img.width, img.height


def delete_files(*rel_paths: str | None) -> None:
    for rel in rel_paths:
        if rel:
            (upload_dir() / rel).unlink(missing_ok=True)


def delete_product_dir(product_id: int) -> None:
    shutil.rmtree(upload_dir() / "products" / str(product_id), ignore_errors=True)
