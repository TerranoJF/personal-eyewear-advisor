"""Analisis bentuk wajah 5 kelas (Heart, Oblong, Oval, Round, Square).

Membungkus paket model hasil pelatihan di backend/face_model/ (src/ + models/) TANPA mengubahnya:
landmark MediaPipe -> luruskan kepala -> crop 224 -> fitur geometri/kontur + embedding EfficientNet-B0
-> ensambel hybrid. Pra-pemrosesan harus identik dengan training, jadi modul src/ tidak boleh ditulis ulang.

Di sini hanya: memuat sekali, kunci thread, konversi foto -> BGR, dan pemetaan hasil ke istilah aplikasi.
Foto hanya diproses di memori; tidak ada yang disimpan.
"""
import importlib.util
import logging
import os
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

log = logging.getLogger("face")

# Nama kelas model -> nilai FaceShape di aplikasi
CLASS_TO_ID = {"heart": "hati", "oblong": "lonjong", "oval": "oval", "round": "bulat", "square": "kotak"}
MODULE_ORDER = ["config", "face_utils", "embedding", "predictor"]  # urutan memuat modul inferensi
REQUIRED_PACKAGES = ["cv2", "mediapipe", "joblib", "sklearn", "torch", "torchvision"]


class FaceAnalysisError(Exception):
    def __init__(self, message: str, status: int = 422):
        super().__init__(message)
        self.status = status


class ServiceUnavailable(FaceAnalysisError):
    def __init__(self, message: str):
        super().__init__(message, 503)


@dataclass
class FaceResult:
    face_shape: str
    confidence: float
    probabilities: dict[str, float]
    low_confidence: bool
    ambiguous: bool
    runner_up: str | None = None
    warnings: list[str] = field(default_factory=list)


def _load_inference_modules(src: Path):
    """Muat 4 modul src/ LANGSUNG DARI FILE-nya dan daftarkan di sys.modules sebelum dieksekusi.
    Modul-modul itu saling mengimpor sebagai top-level (`import config as C`); dengan cara ini impor tersebut
    selalu menunjuk ke file di folder ini, bukan ke modul lain bernama sama (config, predictor) di sys.path."""
    import importlib.util
    import traceback

    for name in MODULE_ORDER:
        if not (src / f"{name}.py").is_file():
            raise ServiceUnavailable(f"File {name}.py tidak ada di {src}. Salin keempat modul: {', '.join(m + '.py' for m in MODULE_ORDER)}.")
    loaded = {}
    for name in MODULE_ORDER:
        f = src / f"{name}.py"
        spec = importlib.util.spec_from_file_location(name, f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            sys.modules.pop(name, None)
            tb = traceback.extract_tb(e.__traceback__)[-1]
            raise ServiceUnavailable(
                f"Gagal mengimpor {f.name}: {type(e).__name__}: {e} (di {Path(tb.filename).name}, baris {tb.lineno}). "
                "File ini kemungkinan bukan versi asli dari paket hasil training. Jalankan: python -m app.face_analysis --diagnose")
        loaded[name] = mod
    if not hasattr(loaded["predictor"], "FaceShapePredictor"):
        found = [n for n in dir(loaded["predictor"]) if n[:1].isupper() and not n.startswith("_")]
        raise ServiceUnavailable(
            f"{src / 'predictor.py'} tidak berisi class FaceShapePredictor (isinya: {found or 'tidak ada class'}). "
            "Itu bukan predictor.py dari paket hasil training. Jalankan: python -m app.face_analysis --diagnose")
    return loaded["face_utils"], loaded["predictor"]


class FaceAnalyzer:
    """predictor: objek dengan .classes dan .predict_bgr(img_bgr) -> dict (kontrak predictor.py hasil training).
    Diterima lewat konstruktor agar logika pembungkus bisa diuji tanpa torch/mediapipe."""

    def __init__(self, predictor, min_confidence: float = 0.5):
        self._p = predictor
        self._min_conf = min_confidence
        self._lock = threading.Lock()  # detektor MediaPipe tidak aman dipakai dari banyak thread sekaligus
        self._labels: dict[str, str] = {}
        for c in predictor.classes:
            key = str(c).strip().lower()
            if key not in CLASS_TO_ID:
                raise ServiceUnavailable(f"Kelas model tidak dikenali: {c!r}. Yang diharapkan: {', '.join(CLASS_TO_ID)}.")
            self._labels[str(c)] = CLASS_TO_ID[key]

    def analyze(self, img: Image.Image) -> FaceResult:
        bgr = np.ascontiguousarray(np.asarray(img.convert("RGB"), dtype=np.uint8)[:, :, ::-1])  # predictor memakai BGR (OpenCV)
        with self._lock:
            out = self._p.predict_bgr(bgr)
        if not out["ok"]:
            raise FaceAnalysisError(" ".join(out["errors"]) or "Foto tidak dapat dianalisis.")
        probs = {self._labels[c]: round(float(p), 4) for c, p in out["probs"].items()}
        top2 = out.get("top2") or []
        return FaceResult(
            face_shape=self._labels[out["shape"]],
            confidence=round(float(out["confidence"]), 4),
            probabilities=probs,
            low_confidence=float(out["confidence"]) < self._min_conf,
            ambiguous=bool(out.get("ambiguous")),
            runner_up=self._labels[top2[1][0]] if len(top2) > 1 else None,
            warnings=list(out.get("warnings", [])),
        )

    @classmethod
    def from_dir(cls, model_dir: Path, min_confidence: float) -> "FaceAnalyzer":
        src, models = model_dir / "src", model_dir / "models"
        bundle, landmarker = models / "face_shape_model.joblib", models / "face_landmarker_v2_with_blendshapes.task"
        for path, name in ((src / "predictor.py", "modul inferensi (src/predictor.py)"), (bundle, "model (.joblib)"), (landmarker, "model landmark (.task)")):
            if not path.is_file():
                raise ServiceUnavailable(f"File {name} tidak ditemukan di {path}. Lihat backend/face_model/README.md")
        for pkg in REQUIRED_PACKAGES:
            if importlib.util.find_spec(pkg) is None:
                raise ServiceUnavailable(f"Paket {pkg} belum terpasang. Jalankan: pip install -r requirements-face.txt")

        F, P = _load_inference_modules(src)
        try:
            predictor = P.FaceShapePredictor(bundle, detector=F.make_detector(landmarker, num_faces=2))
        except Exception as e:
            raise ServiceUnavailable(f"Gagal memuat model wajah: {e}")
        try:  # pemanasan: memuat backbone CNN (unduh bobot sekali) agar permintaan pertama tidak lambat/gagal
            predictor._embed(np.zeros((224, 224, 3), dtype=np.uint8))
        except Exception as e:
            raise ServiceUnavailable(f"Gagal memuat backbone CNN (butuh internet sekali untuk mengunduh bobot EfficientNet): {e}")
        return cls(predictor, min_confidence)


_analyzer: FaceAnalyzer | None = None
_load_lock = threading.Lock()


def get_analyzer() -> FaceAnalyzer:
    """Dimuat sekali dan dipakai ulang. Kegagalan tidak di-cache: perbaiki lalu coba lagi tanpa restart."""
    global _analyzer
    with _load_lock:
        if _analyzer is None:
            _analyzer = FaceAnalyzer.from_dir(Path(os.getenv("FACE_MODEL_DIR", "face_model")).resolve(), float(os.getenv("FACE_MIN_CONFIDENCE", "0.5")))
            log.info("Model analisis wajah dimuat")
        return _analyzer


def status() -> tuple[bool, str | None]:
    try:
        get_analyzer()
        return True, None
    except ServiceUnavailable as e:
        return False, str(e)


def diagnose(model_dir: Path) -> None:
    """Tampilkan apa yang sebenarnya ada di folder model (ukuran, hash, class, impor) untuk mencocokkan dengan paket asli."""
    import hashlib
    import re

    print(f"Folder model: {model_dir}\n")
    files = [f"src/{m}.py" for m in MODULE_ORDER] + ["models/face_shape_model.joblib", "models/face_landmarker_v2_with_blendshapes.task"]
    for rel in files:
        p = model_dir / rel
        if p.is_file():
            print(f"  ada     {rel:<58}{p.stat().st_size:>10} byte  sha256={hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
        else:
            print(f"  HILANG  {rel}")
    src = model_dir / "src"
    if src.is_dir():
        extra = sorted(p.name for p in src.iterdir() if p.name not in {f"{m}.py" for m in MODULE_ORDER})
        if extra:
            print("\nFile/folder lain di src/ (tidak seharusnya ada kecuali __pycache__):", extra)
    for name in MODULE_ORDER:
        f = src / f"{name}.py"
        if f.is_file():
            text = f.read_text(encoding="utf-8", errors="replace")
            classes = re.findall(r"^class\s+(\w+)", text, re.M)
            imports = [ln.strip() for ln in text.splitlines() if re.match(r"\s*(import|from)\s", ln)]
            print(f"\n[{name}.py] class: {classes or '-'}")
            for ln in imports[:12]:
                print("    ", ln)


if __name__ == "__main__":  # python -m app.face_analysis [foto.jpg]
    import sys as _sys

    from dotenv import load_dotenv

    load_dotenv()
    if len(_sys.argv) > 1 and _sys.argv[1] == "--diagnose":
        diagnose(Path(os.getenv("FACE_MODEL_DIR", "face_model")).resolve())
        raise SystemExit(0)
    ok, reason = status()
    print("Model dimuat:", "OK" if ok else f"GAGAL - {reason}")
    if ok and len(_sys.argv) > 1:
        from . import images as imgs

        try:
            r = get_analyzer().analyze(imgs.process_user_photo(Path(_sys.argv[1]).read_bytes()))
            print(f"Bentuk wajah: {r.face_shape} (keyakinan {r.confidence:.0%}){' - RENDAH' if r.low_confidence else ''}"
                  f"{f' | mirip juga: {r.runner_up}' if r.ambiguous else ''}")
            print("Probabilitas:", r.probabilities)
            for w in r.warnings:
                print("Saran:", w)
        except (FaceAnalysisError, imgs.ImageError) as e:
            print("Ditolak:", e)
