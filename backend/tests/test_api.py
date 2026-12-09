"""Tes API. Jalankan dari folder backend:  pip install -r requirements-dev.txt  lalu  pytest"""
import io

# Environment tes (database + folder upload sementara) diatur di tests/conftest.py

import pytest  # noqa: E402
from PIL import Image  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def auth(client):
    r = client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "admin123"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_categories_contract(client):
    categories = client.get("/api/categories").json()
    assert categories["usage"] == ["harian", "kantor", "olahraga", "mengemudi", "layar"]
    assert categories["style"] == ["minimalis", "klasik", "modern", "vintage", "bold", "elegan"]
    assert set(categories["color"]) == {"hitam", "tortoise", "emas", "perak", "cokelat", "transparan"}
    assert categories["face_shape"] == ["oval", "lonjong", "kotak", "bulat", "hati"]
    assert categories["budget"][-1] == {"name": "Bespoke", "min": 2_000_000, "max": None}


def test_recommendations_masih_mengembalikan_501(client):
    response = client.post("/api/recommendations")
    assert response.status_code == 501
    assert response.json()["detail"] == "Recommendation engine belum diimplementasikan"


def test_public_hanya_produk_aktif(client):
    items = client.get("/api/frames").json()
    assert len(items) == 10
    assert all(p["status"] == "active" for p in items)


def test_filter_bentuk_wajah(client):
    items = client.get("/api/frames?face_shape=hati").json()
    assert items and all("hati" in p["face_shapes"] for p in items)


def test_produk_nonaktif_tidak_bisa_dibuka_publik(client):
    assert client.get("/api/frames/11").status_code == 404  # nonaktif
    assert client.get("/api/frames/12").status_code == 404  # menunggu validasi


def test_endpoint_admin_butuh_token(client):
    assert client.get("/api/admin/frames").status_code == 401
    assert client.get("/api/admin/frames", headers={"Authorization": "Bearer palsu"}).status_code == 401


def test_login_salah(client):
    r = client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "salah"})
    assert r.status_code == 401


def test_admin_melihat_semua_status(client, auth):
    assert len(client.get("/api/admin/frames", headers=auth).json()) == 14
    assert len(client.get("/api/admin/frames?status=pending", headers=auth).json()) == 3


def _png(w=1600, h=1200) -> tuple[str, bytes, str]:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), "#999999").save(buf, "PNG")
    return ("foto.png", buf.getvalue(), "image/png")


def _draft(client):
    base = {k: v for k, v in client.get("/api/frames").json()[0].items() if k not in ("id", "images")}
    base.update(sku="TES-1", status="inactive")  # produk baru dibuat sebagai draft
    return base


def test_crud_dan_status(client, auth):
    base = _draft(client)
    r = client.post("/api/admin/frames", json=base, headers=auth)
    assert r.status_code == 201
    pid = r.json()["id"]

    assert client.post("/api/admin/frames", json=base, headers=auth).status_code == 409  # SKU ganda

    base["name"] = "Nama Baru"
    assert client.put(f"/api/admin/frames/{pid}", json=base, headers=auth).json()["name"] == "Nama Baru"

    r = client.patch(f"/api/admin/frames/{pid}/status", json={"status": "revision", "revision_note": "foto buram"}, headers=auth)
    assert r.json()["status"] == "revision" and r.json()["revision_note"] == "foto buram"
    assert client.get(f"/api/frames/{pid}").status_code == 404  # tidak aktif -> tidak tampil

    assert client.delete(f"/api/admin/frames/{pid}", headers=auth).status_code == 204
    assert client.delete(f"/api/admin/frames/{pid}", headers=auth).status_code == 404


def test_seed_punya_4_foto_placeholder_dan_bisa_diakses(client):
    p = client.get("/api/frames/1").json()
    assert [i["slot"] for i in p["images"]] == ["front", "side", "worn", "detail"]  # urutan tampil
    assert client.get(p["images"][0]["url"]).status_code == 200
    assert client.get(p["images"][0]["thumb_url"]).status_code == 200


def test_produk_aktif_wajib_punya_foto_depan(client, auth):
    base = _draft(client) | {"sku": "TES-2", "status": "active"}
    assert client.post("/api/admin/frames", json=base, headers=auth).status_code == 422  # belum ada foto
    pid = client.post("/api/admin/frames", json=base | {"status": "inactive"}, headers=auth).json()["id"]
    assert client.patch(f"/api/admin/frames/{pid}/status", json={"status": "active"}, headers=auth).status_code == 422
    assert client.post(f"/api/admin/frames/{pid}/images/front", files={"file": _png()}, headers=auth).status_code == 200
    assert client.patch(f"/api/admin/frames/{pid}/status", json={"status": "active"}, headers=auth).status_code == 200
    # foto depan tidak boleh dihapus selama produk aktif
    assert client.delete(f"/api/admin/frames/{pid}/images/front", headers=auth).status_code == 422
    client.patch(f"/api/admin/frames/{pid}/status", json={"status": "inactive"}, headers=auth)
    assert client.delete(f"/api/admin/frames/{pid}/images/front", headers=auth).status_code == 200
    client.delete(f"/api/admin/frames/{pid}", headers=auth)


def test_upload_ganti_dan_hapus_file_di_disk(client, auth):
    from app.images import upload_dir

    pid = client.post("/api/admin/frames", json=_draft(client) | {"sku": "TES-3"}, headers=auth).json()["id"]
    r1 = client.post(f"/api/admin/frames/{pid}/images/side", files={"file": _png()}, headers=auth).json()
    old = upload_dir() / r1["images"][0]["url"].removeprefix("/media/")
    assert old.exists()

    r2 = client.post(f"/api/admin/frames/{pid}/images/side", files={"file": _png()}, headers=auth).json()  # ganti
    assert len(r2["images"]) == 1  # tetap satu foto per slot
    assert not old.exists()  # file lama dibersihkan

    client.post(f"/api/admin/frames/{pid}/images/front", files={"file": _png()}, headers=auth)
    assert [i["slot"] for i in client.get("/api/admin/frames", headers=auth).json()[-1]["images"]] == ["front", "side"]

    assert client.delete(f"/api/admin/frames/{pid}", headers=auth).status_code == 204
    assert not (upload_dir() / "products" / str(pid)).exists()  # folder produk ikut terhapus


def test_validasi_upload(client, auth):
    pid = client.post("/api/admin/frames", json=_draft(client) | {"sku": "TES-4"}, headers=auth).json()["id"]
    url = f"/api/admin/frames/{pid}/images/front"
    assert client.post(url, files={"file": _png(100, 100)}, headers=auth).status_code == 422  # resolusi kecil
    assert client.post(url, files={"file": ("a.png", b"bukan gambar", "image/png")}, headers=auth).status_code == 422  # isi palsu
    assert client.post(url, files={"file": ("a.png", b"0" * (5 * 1024 * 1024 + 10), "image/png")}, headers=auth).status_code == 413
    assert client.post(f"/api/admin/frames/{pid}/images/atas", files={"file": _png()}, headers=auth).status_code == 404  # slot salah
    assert client.post(url, files={"file": _png()}).status_code == 401  # tanpa token
    client.delete(f"/api/admin/frames/{pid}", headers=auth)


def test_sesi_dan_preferensi(client):
    sid = client.post("/api/sessions").json()["session_id"]
    pref = {"face_shape": "oval", "usages": ["kantor"], "style": "minimalis", "color": "emas", "budget": 3}
    assert client.put(f"/api/sessions/{sid}/preferences", json=pref).status_code == 204
    assert client.put("/api/sessions/tidak-ada/preferences", json=pref).status_code == 404
    assert client.put(f"/api/sessions/{sid}/preferences", json={**pref, "usages": []}).status_code == 422
