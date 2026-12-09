"""Tes pembungkus analisis wajah TANPA torch/mediapipe: predictor ditiru sesuai kontrak src/predictor.py.
Pengujian dengan model asli: python -m app.face_analysis foto.jpg"""
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import face_analysis as fa
from app.main import app

CLASSES = ["Heart", "Oblong", "Oval", "Round", "Square"]


class FakePredictor:
    """Meniru FaceShapePredictor: classes + predict_bgr(img_bgr) -> dict."""
    classes = CLASSES

    def __init__(self, probs=(0.05, 0.10, 0.70, 0.10, 0.05), errors=(), warnings=(), boom=False):
        self.probs, self.errors, self.warnings, self.boom = probs, list(errors), list(warnings), boom
        self.last_input = None

    def predict_bgr(self, img_bgr):
        if self.boom:
            raise RuntimeError("torch error")
        self.last_input = img_bgr
        out = {"ok": False, "errors": self.errors, "warnings": self.warnings, "shape": None, "confidence": None, "probs": {}, "top2": [], "ambiguous": False, "metrics": {}}
        if self.errors:
            return out
        order = np.argsort(-np.array(self.probs))
        P = list(self.probs)
        out.update(ok=True, shape=CLASSES[order[0]], confidence=P[order[0]], probs=dict(zip(CLASSES, P)),
                   top2=[(CLASSES[i], P[i]) for i in order[:2]], ambiguous=bool(P[order[0]] - P[order[1]] < 0.10))
        return out


def analyzer(**kw):
    return fa.FaceAnalyzer(FakePredictor(**kw), min_confidence=0.5)


def png(w=800, h=800, color="#bbbbbb") -> tuple[str, bytes, str]:
    buf = io.BytesIO(); Image.new("RGB", (w, h), color).save(buf, "PNG")
    return ("foto.png", buf.getvalue(), "image/png")


# ---------- pembungkus ----------
def test_lima_kelas_dipetakan_ke_istilah_aplikasi():
    for i, expected in enumerate(["hati", "lonjong", "oval", "bulat", "kotak"]):
        p = [0.02] * 5; p[i] = 0.92
        r = analyzer(probs=tuple(p)).analyze(Image.new("RGB", (600, 600)))
        assert r.face_shape == expected
        assert set(r.probabilities) == {"hati", "lonjong", "oval", "bulat", "kotak"}


def test_hasil_lengkap_dan_kelas_terdekat():
    r = analyzer(probs=(0.05, 0.36, 0.40, 0.14, 0.05), warnings=["Wajah sedikit menoleh; hasil bisa kurang akurat."]).analyze(Image.new("RGB", (600, 600)))
    assert r.face_shape == "oval" and r.runner_up == "lonjong"
    assert r.ambiguous is True  # selisih 0.04 < 0.10
    assert r.warnings == ["Wajah sedikit menoleh; hasil bisa kurang akurat."]
    assert r.low_confidence is True  # 0.40 < 0.5


def test_yakin_tidak_ambigu():
    r = analyzer().analyze(Image.new("RGB", (600, 600)))
    assert r.face_shape == "oval" and r.confidence == 0.7 and not r.ambiguous and not r.low_confidence


def test_input_ke_predictor_berformat_bgr():
    fake = FakePredictor()
    fa.FaceAnalyzer(fake).analyze(Image.new("RGB", (600, 600), (255, 0, 0)))  # merah murni (RGB)
    px = fake.last_input[0, 0]
    assert fake.last_input.shape == (600, 600, 3) and fake.last_input.flags["C_CONTIGUOUS"]
    assert list(px) == [0, 0, 255]  # BGR: biru=0, hijau=0, merah=255


def test_error_kualitas_dari_predictor_jadi_penolakan():
    with pytest.raises(fa.FaceAnalysisError, match="Wajah tidak terdeteksi"):
        analyzer(errors=["Wajah tidak terdeteksi."]).analyze(Image.new("RGB", (600, 600)))
    with pytest.raises(fa.FaceAnalysisError, match="menoleh terlalu jauh") as e:
        analyzer(errors=["Wajah menoleh terlalu jauh. Hadapkan wajah lurus ke kamera."]).analyze(Image.new("RGB", (600, 600)))
    assert e.value.status == 422


def test_kelas_model_tidak_dikenali_ditolak_saat_dimuat():
    class Bad(FakePredictor):
        classes = ["Heart", "Diamond", "Oval", "Round", "Square"]
    with pytest.raises(fa.ServiceUnavailable, match="tidak dikenali"):
        fa.FaceAnalyzer(Bad())


def test_folder_model_belum_ada_jadi_503_dengan_petunjuk(tmp_path):
    with pytest.raises(fa.ServiceUnavailable, match="face_model/README.md"):
        fa.FaceAnalyzer.from_dir(tmp_path, 0.5)


# ---------- endpoint ----------
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def use(monkeypatch, a):
    monkeypatch.setattr("app.routers.face.fa.get_analyzer", lambda: a)


def test_status_dan_analyze_saat_model_belum_ada(client):
    r = client.get("/api/face/status").json()
    assert r["available"] is False and r["reason"]
    assert client.post("/api/face/analyze", files={"file": png()}).status_code == 503  # bukan 500 (NFR-02)


def test_analyze_berhasil_membawa_semua_field_dan_catat_ke_sesi(client, monkeypatch):
    use(monkeypatch, analyzer(probs=(0.05, 0.36, 0.40, 0.14, 0.05), warnings=["Kepala cukup miring; hasil bisa kurang akurat."]))
    sid = client.post("/api/sessions").json()["session_id"]
    r = client.post("/api/face/analyze", files={"file": png()}, data={"session_id": sid})
    assert r.status_code == 200
    body = r.json()
    assert body["face_shape"] == "oval" and body["runner_up"] == "lonjong" and body["ambiguous"] is True
    assert body["warnings"] == ["Kepala cukup miring; hasil bisa kurang akurat."]
    assert set(body["probabilities"]) == {"hati", "lonjong", "oval", "bulat", "kotak"}
    from app.db import SessionLocal
    from app.models import AdvisorSession
    with SessionLocal() as db:
        assert db.get(AdvisorSession, sid).face_attrs == {"face_shape": "oval", "confidence": 0.4}


def test_analyze_ditolak_predictor_422_dengan_pesan(client, monkeypatch):
    use(monkeypatch, analyzer(errors=["Wajah tidak terdeteksi."]))
    r = client.post("/api/face/analyze", files={"file": png()})
    assert r.status_code == 422 and "tidak terdeteksi" in r.json()["detail"]


def test_analyze_validasi_foto_sebelum_analisis(client, monkeypatch):
    use(monkeypatch, analyzer())
    assert client.post("/api/face/analyze", files={"file": png(100, 100)}).status_code == 422
    assert client.post("/api/face/analyze", files={"file": ("a.png", b"bukan gambar", "image/png")}).status_code == 422
    assert client.post("/api/face/analyze", files={"file": ("a.png", b"0" * (5 * 1024 * 1024 + 10), "image/png")}).status_code == 413


def test_kegagalan_tak_terduga_jadi_503(client, monkeypatch):
    use(monkeypatch, analyzer(boom=True))
    assert client.post("/api/face/analyze", files={"file": png()}).status_code == 503


def test_foto_pengguna_tidak_disimpan_di_disk(client, monkeypatch):
    from app.images import upload_dir
    use(monkeypatch, analyzer())
    before = {p for p in upload_dir().rglob("*") if p.is_file()}
    client.post("/api/face/analyze", files={"file": png()})
    assert {p for p in upload_dir().rglob("*") if p.is_file()} == before  # FR-15


# ---------- pemuat modul inferensi (melindungi dari file salah / nama bentrok) ----------
import sys  # noqa: E402


def _write(d, name, text):
    (d / name).write_text(text, encoding="utf-8")


def _pkg(tmp_path, predictor_text=None, config_text="MARK = 'asli'\n"):
    src = tmp_path / "src"; src.mkdir()
    _write(src, "config.py", config_text)
    _write(src, "face_utils.py", "import config as C\n")
    _write(src, "embedding.py", "")
    _write(src, "predictor.py", predictor_text or "import config as C\nimport face_utils as F\nclass FaceShapePredictor:\n    mark = C.MARK\n")
    return src


@pytest.fixture(autouse=True)
def _bersihkan_modul():
    yield
    for n in fa.MODULE_ORDER:
        sys.modules.pop(n, None)


def test_pemuat_menolak_file_hilang(tmp_path):
    src = _pkg(tmp_path); (src / "embedding.py").unlink()
    with pytest.raises(fa.ServiceUnavailable, match=r"embedding\.py tidak ada"):
        fa._load_inference_modules(src)


def test_pemuat_menolak_predictor_tanpa_class(tmp_path):
    src = _pkg(tmp_path, predictor_text="def predict(x):\n    return x\nclass Lain:\n    pass\n")
    with pytest.raises(fa.ServiceUnavailable, match="tidak berisi class FaceShapePredictor") as e:
        fa._load_inference_modules(src)
    assert "Lain" in str(e.value) and "--diagnose" in str(e.value)


def test_pemuat_menunjuk_file_dan_baris_penyebab_impor_gagal(tmp_path):
    src = _pkg(tmp_path, predictor_text="from backend.face_model.src import config\nclass FaceShapePredictor: pass\n")
    with pytest.raises(fa.ServiceUnavailable, match=r"predictor\.py.*No module named 'backend'.*baris 1"):
        fa._load_inference_modules(src)


def test_pemuat_tidak_terbajak_modul_bernama_sama(tmp_path):
    decoy = tmp_path / "decoy"; decoy.mkdir()
    (decoy / "config.py").write_text("MARK = 'PALSU'\n"); (decoy / "predictor.py").write_text("class FaceShapePredictor: mark = 'PALSU'\n")
    sys.path.insert(0, str(decoy))
    try:
        sys.modules.pop("config", None)
        _, P = fa._load_inference_modules(_pkg(tmp_path))
    finally:
        sys.path.remove(str(decoy))
    assert P.FaceShapePredictor.mark == "asli"  # memakai config.py dari src/, bukan decoy di sys.path


def test_diagnose_mencetak_ukuran_hash_dan_class(tmp_path, capsys):
    _pkg(tmp_path)
    fa.diagnose(tmp_path)
    out = capsys.readouterr().out
    assert "src/predictor.py" in out and "sha256=" in out and "FaceShapePredictor" in out and "HILANG  models/face_shape_model.joblib" in out
