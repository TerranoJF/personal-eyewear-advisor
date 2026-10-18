"""Tes API. Jalankan dari folder backend:  pip install -r requirements-dev.txt  lalu  pytest"""
import os
import tempfile

# Pakai database sementara agar tidak menyentuh app.db milik kamu.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["ADMIN_EMAIL"] = "admin@eyeframe.id"
os.environ["ADMIN_PASSWORD"] = "admin123"
os.environ["JWT_SECRET"] = "secret-khusus-tes"

import pytest  # noqa: E402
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


def test_crud_dan_status(client, auth):
    base = {k: v for k, v in client.get("/api/frames").json()[0].items() if k != "id"}
    base["sku"] = "TES-1"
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


def test_sesi_dan_preferensi(client):
    sid = client.post("/api/sessions").json()["session_id"]
    pref = {"face_shape": "oval", "usages": ["kantor"], "style": "minimalis", "color": "emas", "budget": 3}
    assert client.put(f"/api/sessions/{sid}/preferences", json=pref).status_code == 204
    assert client.put("/api/sessions/tidak-ada/preferences", json=pref).status_code == 404
    assert client.put(f"/api/sessions/{sid}/preferences", json={**pref, "usages": []}).status_code == 422