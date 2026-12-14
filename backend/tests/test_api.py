"""Tes API. Jalankan dari folder backend:  pip install -r requirements-dev.txt  lalu  pytest"""
import io
import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

# Environment tes (database + folder upload sementara) diatur di tests/conftest.py

import pytest  # noqa: E402
from PIL import Image  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import ensure_product_submitted_at  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas import format_submitted_ago  # noqa: E402
from app.seed import load_seed_frames  # noqa: E402


def test_submitted_ago_dihitung_dari_timestamp():
    now = datetime(2026, 12, 14, 0, 0, tzinfo=timezone.utc)
    assert format_submitted_ago(now - timedelta(minutes=25), now) == "25 Menit lalu"
    assert format_submitted_ago(now - timedelta(hours=2), now) == "2 Jam lalu"
    assert format_submitted_ago(None, now) is None


def test_semua_seed_memiliki_kolom_tabel_products():
    assert load_seed_frames()


def test_seed_submission_api_returns_timestamp_and_relative_age(client, auth):
    response = client.get("/api/admin/frames?status=pending", headers=auth)
    assert response.status_code == 200
    frame = next(item for item in response.json() if item["code"] == "FRM-2024-089")
    assert frame["submitted_at"] == "2026-12-13T16:19:36"
    assert frame["submitted_ago"].endswith("lalu") or frame["submitted_ago"] == "Baru saja"


def test_migrasi_tanggal_pengajuan_dari_kolom_lama():
    database_engine = create_engine("sqlite://")
    try:
        with database_engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE TABLE products (id INTEGER PRIMARY KEY, submitted_ago VARCHAR(40))"
            )
            connection.exec_driver_sql(
                "INSERT INTO products (id, submitted_ago) VALUES (1, '25 Menit lalu')"
            )
        ensure_product_submitted_at(database_engine)
        with database_engine.connect() as connection:
            migrated = connection.execute(
                text("SELECT submitted_at FROM products WHERE id = 1")
            ).scalar_one()
        assert migrated
    finally:
        database_engine.dispose()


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


def test_kuota_free_maksimal_dua_konsultasi_dan_berlaku_bersama(client):
    visitor_id = str(uuid.uuid4())
    status_url = f"/api/free-usage?visitor_id={visitor_id}"
    assert client.get(status_url).json() == {
        "month": datetime.now(timezone.utc).strftime("%Y-%m"),
        "limit": 2,
        "used": 0,
        "remaining": 2,
    }

    for expected_used in (1, 2):
        response = client.post("/api/free-usage/consume", json={"visitor_id": visitor_id})
        assert response.status_code == 200
        assert response.json()["used"] == expected_used
        assert response.json()["remaining"] == 2 - expected_used

    exhausted = client.post("/api/free-usage/consume", json={"visitor_id": visitor_id})
    assert exhausted.status_code == 429
    assert client.get(status_url).json()["used"] == 2


def test_kuota_free_reset_di_bulan_baru(client, monkeypatch):
    from app.routers import public

    visitor_id = str(uuid.uuid4())
    monkeypatch.setattr(public, "_current_month", lambda: "2026-11")
    assert client.post("/api/free-usage/consume", json={"visitor_id": visitor_id}).json()["used"] == 1

    monkeypatch.setattr(public, "_current_month", lambda: "2026-12")
    response = client.get(f"/api/free-usage?visitor_id={visitor_id}")
    assert response.json() == {"month": "2026-12", "limit": 2, "used": 0, "remaining": 2}


def test_kuota_free_menolak_id_pengunjung_invalid(client):
    assert client.get("/api/free-usage?visitor_id=bukan-uuid").status_code == 422
    assert client.post("/api/free-usage/consume", json={"visitor_id": "bukan-uuid"}).status_code == 422


def test_kuota_free_membatasi_laju_per_ip(client, monkeypatch):
    from app.routers import public

    public._free_requests.clear()
    now = [1_000.0]
    monkeypatch.setattr(public, "time", SimpleNamespace(monotonic=lambda: now[0]))
    try:
        for _ in range(public.FREE_RATE_LIMIT):
            visitor_id = str(uuid.uuid4())
            response = client.get(f"/api/free-usage?visitor_id={visitor_id}")
            assert response.status_code == 200

        visitor_id = str(uuid.uuid4())
        assert client.get(f"/api/free-usage?visitor_id={visitor_id}").status_code == 429
    finally:
        public._free_requests.clear()


def test_login_google_membuat_akun_free_dan_memisahkannya_dari_admin(client, monkeypatch):
    from app.routers import auth as auth_router

    claims = {
        "sub": "google-user-001",
        "email": "user@example.com",
        "email_verified": True,
        "name": "Eyewear User",
        "picture": "https://example.com/avatar.png",
    }
    monkeypatch.setattr(auth_router, "_verify_google_credential", lambda _: claims)

    response = client.post("/api/auth/google", json={"credential": "google-id-token"})
    assert response.status_code == 200
    result = response.json()
    assert result["user"]["email"] == "user@example.com"
    assert result["user"]["name"] == "Eyewear User"
    assert result["user"]["plan"] == "free"
    headers = {"Authorization": f"Bearer {result['access_token']}"}

    assert client.get("/api/auth/me", headers=headers).json()["id"] == result["user"]["id"]
    assert client.get("/api/admin/frames", headers=headers).status_code == 401
    assert client.get("/api/auth/me").status_code == 401

    from app.db import SessionLocal
    from app.models import UserAccount

    db = SessionLocal()
    try:
        account = db.get(UserAccount, result["user"]["id"])
        account.premium_until = datetime.now(timezone.utc) + timedelta(days=30)
        db.commit()
    finally:
        db.close()
    premium = client.get("/api/auth/me", headers=headers).json()
    assert premium["plan"] == "pro"
    assert premium["premium_until"]

    second_login = client.post("/api/auth/google", json={"credential": "another-google-id-token"})
    assert second_login.status_code == 200
    assert second_login.json()["user"]["id"] == result["user"]["id"]
    assert second_login.json()["user"]["plan"] == "pro"


def test_login_google_menolak_email_tidak_terverifikasi(client, monkeypatch):
    from app.routers import auth as auth_router

    monkeypatch.setattr(auth_router, "_verify_google_credential", lambda _: {
        "sub": "unverified-user",
        "email": "unverified@example.com",
        "email_verified": False,
    })
    response = client.post("/api/auth/google", json={"credential": "google-id-token"})
    assert response.status_code == 401


def test_login_google_memerlukan_client_id_backend(client, monkeypatch):
    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)
    response = client.post("/api/auth/google", json={"credential": "google-id-token"})
    assert response.status_code == 503


def _login_google_user(client, monkeypatch, subject="sandbox-user"):
    from app.routers import auth as auth_router

    monkeypatch.setattr(auth_router, "_verify_google_credential", lambda _: {
        "sub": subject,
        "email": f"{subject}@example.com",
        "email_verified": True,
        "name": "Sandbox User",
    })
    response = client.post("/api/auth/google", json={"credential": "test-token"})
    assert response.status_code == 200
    return response.json(), {"Authorization": f"Bearer {response.json()['access_token']}"}


def _payment_notification(order_id, server_key, gross_amount="25000.00"):
    status_code = "200"
    signature = hashlib.sha512(f"{order_id}{status_code}{gross_amount}{server_key}".encode()).hexdigest()
    return {
        "order_id": order_id,
        "status_code": status_code,
        "gross_amount": gross_amount,
        "signature_key": signature,
    }


def test_midtrans_checkout_membuat_order_unik_dan_harga_server(client, monkeypatch):
    from app.routers import payments

    monkeypatch.setenv("MIDTRANS_SERVER_KEY", "SB-Mid-server-test")
    response_body = {"token": "snap-token-test"}
    requests = []

    def fake_request(method, url, **kwargs):
        requests.append((method, url, kwargs))
        return SimpleNamespace(status_code=201, json=lambda: response_body)

    monkeypatch.setattr(payments.httpx, "request", fake_request)
    _, headers = _login_google_user(client, monkeypatch)

    first = client.post("/api/payments/midtrans/checkout", headers=headers)
    second = client.post("/api/payments/midtrans/checkout", headers=headers)
    assert first.status_code == second.status_code == 200
    assert first.json()["amount"] == 25_000
    assert first.json()["duration_days"] == 30
    assert first.json()["snap_token"] == "snap-token-test"
    assert first.json()["order_id"] != second.json()["order_id"]
    assert all(request[0] == "POST" and request[1] == payments.MIDTRANS_SNAP_URL for request in requests)
    assert all(request[2]["json"]["transaction_details"]["gross_amount"] == 25_000 for request in requests)


def test_midtrans_checkout_menolak_server_key_kosong(client, monkeypatch):
    monkeypatch.delenv("MIDTRANS_SERVER_KEY", raising=False)
    _, headers = _login_google_user(client, monkeypatch, "no-key-user")
    response = client.post("/api/payments/midtrans/checkout", headers=headers)
    assert response.status_code == 503


def test_midtrans_webhook_memverifikasi_status_dan_idempotent(client, monkeypatch):
    from app.db import SessionLocal
    from app.models import PaymentOrder, UserAccount
    from app.routers import payments

    server_key = "SB-Mid-server-test"
    monkeypatch.setenv("MIDTRANS_SERVER_KEY", server_key)
    user_response, headers = _login_google_user(client, monkeypatch, "paid-user")
    db = SessionLocal()
    try:
        db.add(PaymentOrder(order_id="PEA-payment-idempotent", user_id=user_response["user"]["id"], amount=25_000))
        db.commit()
    finally:
        db.close()

    status_payload = {
        "order_id": "PEA-payment-idempotent",
        "status_code": "200",
        "gross_amount": "25000.00",
        "currency": "IDR",
        "transaction_status": "settlement",
        "fraud_status": "accept",
        "transaction_id": "midtrans-transaction-id",
    }
    monkeypatch.setattr(payments.httpx, "request", lambda method, url, **kwargs: SimpleNamespace(
        status_code=200,
        json=lambda: status_payload,
    ))
    notification = _payment_notification("PEA-payment-idempotent", server_key)

    first = client.post("/api/payments/midtrans/notification", json=notification)
    expiry_after_first = client.get("/api/auth/me", headers=headers).json()["premium_until"]
    second = client.post("/api/payments/midtrans/notification", json=notification)
    expiry_after_second = client.get("/api/auth/me", headers=headers).json()["premium_until"]
    assert first.status_code == second.status_code == 200
    assert first.json()["status"] == second.json()["status"] == "paid"
    assert expiry_after_first == expiry_after_second

    db = SessionLocal()
    try:
        order = db.query(PaymentOrder).filter_by(order_id="PEA-payment-idempotent").one()
        user = db.get(UserAccount, user_response["user"]["id"])
        assert order.status == "paid"
        assert order.midtrans_transaction_id == "midtrans-transaction-id"
        assert user.premium_until is not None
    finally:
        db.close()


def test_midtrans_webhook_rejects_bad_signature_and_wrong_amount(client, monkeypatch):
    from app.db import SessionLocal
    from app.models import PaymentOrder
    from app.routers import payments

    server_key = "SB-Mid-server-test"
    monkeypatch.setenv("MIDTRANS_SERVER_KEY", server_key)
    user_response, _ = _login_google_user(client, monkeypatch, "invalid-payment-user")
    db = SessionLocal()
    try:
        db.add(PaymentOrder(order_id="PEA-payment-validation", user_id=user_response["user"]["id"], amount=25_000))
        db.commit()
    finally:
        db.close()

    request_count = []
    monkeypatch.setattr(payments.httpx, "request", lambda *args, **kwargs: request_count.append(args))
    bad_signature = _payment_notification("PEA-payment-validation", server_key)
    bad_signature["signature_key"] = "invalid"
    assert client.post("/api/payments/midtrans/notification", json=bad_signature).status_code == 401
    assert request_count == []

    status_payload = {
        "order_id": "PEA-payment-validation",
        "status_code": "200",
        "gross_amount": "100.00",
        "currency": "IDR",
        "transaction_status": "settlement",
        "fraud_status": "accept",
    }
    monkeypatch.setattr(payments.httpx, "request", lambda *args, **kwargs: SimpleNamespace(
        status_code=200,
        json=lambda: status_payload,
    ))
    valid_signature = _payment_notification("PEA-payment-validation", server_key)
    response = client.post("/api/payments/midtrans/notification", json=valid_signature)
    assert response.status_code == 409


def test_midtrans_sync_hanya_bisa_mengubah_order_milik_user(client, monkeypatch):
    from app.db import SessionLocal
    from app.models import PaymentOrder
    from app.routers import payments

    monkeypatch.setenv("MIDTRANS_SERVER_KEY", "SB-Mid-server-test")
    owner, owner_headers = _login_google_user(client, monkeypatch, "sync-owner")
    _, other_headers = _login_google_user(client, monkeypatch, "sync-other")
    db = SessionLocal()
    try:
        db.add(PaymentOrder(order_id="PEA-user-owned-sync", user_id=owner["user"]["id"], amount=25_000))
        db.commit()
    finally:
        db.close()

    assert client.post(
        "/api/payments/midtrans/orders/PEA-user-owned-sync/sync",
        headers=other_headers,
    ).status_code == 404

    status_payload = {
        "order_id": "PEA-user-owned-sync",
        "status_code": "200",
        "gross_amount": "25000.00",
        "currency": "IDR",
        "transaction_status": "pending",
        "fraud_status": "accept",
    }
    monkeypatch.setattr(payments.httpx, "request", lambda *args, **kwargs: SimpleNamespace(
        status_code=200,
        json=lambda: status_payload,
    ))
    pending = client.post(
        "/api/payments/midtrans/orders/PEA-user-owned-sync/sync",
        headers=owner_headers,
    )
    assert pending.status_code == 200 and pending.json()["status"] == "pending"
    assert client.get("/api/auth/me", headers=owner_headers).json()["plan"] == "free"


def test_public_hanya_produk_aktif(client):
    items = client.get("/api/frames").json()
    expected_count = sum(frame["status"] == "active" for frame in load_seed_frames())
    assert len(items) == expected_count
    assert all(p["status"] == "active" for p in items)


def test_filter_bentuk_wajah(client):
    items = client.get("/api/frames?face_shape=hati").json()
    assert items and all("hati" in p["face_shapes"] for p in items)


def test_filter_katalog_menolak_parameter_tidak_valid(client):
    assert client.get("/api/frames?face_shape=tidak-ada").status_code == 422
    assert client.get("/api/frames?style=tidak-ada").status_code == 422
    assert client.get("/api/frames?color=tidak-ada").status_code == 422
    assert client.get("/api/frames?min_price=-1").status_code == 422
    assert client.get("/api/frames?min_price=600000&max_price=300000").status_code == 422


def test_produk_nonaktif_tidak_bisa_dibuka_publik(client, auth):
    frames = client.get("/api/admin/frames", headers=auth).json()
    unavailable = [frame for frame in frames if frame["status"] != "active"]
    assert unavailable
    for frame in unavailable:
        assert client.get(f"/api/frames/{frame['id']}").status_code == 404


def test_endpoint_admin_butuh_token(client):
    assert client.get("/api/admin/frames").status_code == 401
    assert client.get("/api/admin/frames", headers={"Authorization": "Bearer palsu"}).status_code == 401


def test_login_salah(client):
    r = client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "salah"})
    assert r.status_code == 401


def test_login_membatasi_percobaan_dan_membuka_setelah_window(client, monkeypatch):
    from app.routers import admin

    now = [1_000.0]
    monkeypatch.setattr(admin, "time", SimpleNamespace(time=lambda: now[0]))
    admin._fails.clear()
    try:
        for _ in range(admin.MAX_FAILS):
            response = client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "salah"})
            assert response.status_code == 401

        assert client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "salah"}).status_code == 429

        now[0] += admin.WINDOW + 1
        assert client.post("/api/admin/login", json={"email": "admin@eyeframe.id", "password": "salah"}).status_code == 401
    finally:
        admin._fails.clear()


def test_admin_melihat_semua_status(client, auth):
    frames = load_seed_frames()
    all_frames = client.get("/api/admin/frames", headers=auth).json()
    pending = client.get("/api/admin/frames?status=pending", headers=auth).json()
    assert len(all_frames) == len(frames)
    assert len(pending) == sum(frame["status"] == "pending" for frame in frames)
    assert client.get("/api/admin/frames?status=tidak-ada", headers=auth).status_code == 422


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


def test_validasi_produk_menolak_harga_domain_dan_url_invalid(client, auth):
    base = _draft(client)
    invalid_changes = [
        {"sku": "   "},
        {"price": 0},
        {"old_price": -1},
        {"stock": -1},
        {"lens_mm": -1},
        {"weight_g": -0.1},
        {"style": "tidak-ada"},
        {"usage": ["tidak-ada"]},
        {"face_shapes": ["tidak-ada"]},
        {"purchase_url": "javascript:alert(1)"},
        {"purchase_url": "https://shop.example:invalid"},
        {"variants": [{"name": "  ", "hex": "#123456"}]},
        {"variants": [{"name": "Hitam", "hex": "red"}]},
        {"variants": [{"name": "Hitam", "hex": "#111111", "color": "invalid"}]},
        {"variants": [{"name": "Hitam", "hex": "#111111", "imageUrl": "//outside.example/photo.jpg"}]},
        {"name": "N" * 121},
    ]

    for index, changes in enumerate(invalid_changes):
        response = client.post(
            "/api/admin/frames",
            json=base | {"sku": f"INVALID-{index}"} | changes,
            headers=auth,
        )
        assert response.status_code == 422


def test_preferensi_menolak_domain_invalid_dan_usage_duplikat(client):
    session_id = client.post("/api/sessions").json()["session_id"]
    valid = {"face_shape": "oval", "usages": ["kantor"], "style": "minimalis", "color": "emas", "budget": 3}
    invalid_preferences = [
        {"face_shape": "tidak-ada"},
        {"usages": ["tidak-ada"]},
        {"usages": ["kantor", "kantor"]},
        {"style": "tidak-ada"},
        {"color": "tidak-ada"},
        {"budget": 5},
    ]

    for changes in invalid_preferences:
        response = client.put(
            f"/api/sessions/{session_id}/preferences",
            json=valid | changes,
        )
        assert response.status_code == 422


def test_seed_punya_4_foto_placeholder_dan_bisa_diakses(client):
    p = client.get("/api/frames/1").json()
    assert [i["slot"] for i in p["images"]] == ["front", "side", "worn", "detail"]  # urutan tampil
    assert all("color" not in variant and "imageUrl" not in variant for variant in p["variants"])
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


def test_sku_dinormalisasi_sebelum_diperiksa_keunikannya(client, auth):
    base = _draft(client)
    base["sku"] = "case-test"
    response = client.post("/api/admin/frames", json=base, headers=auth)
    assert response.status_code == 201
    product_id = response.json()["id"]
    assert response.json()["sku"] == "CASE-TEST"
    assert client.post("/api/admin/frames", json=base | {"sku": "CASE-TEST"}, headers=auth).status_code == 409
    assert client.delete(f"/api/admin/frames/{product_id}", headers=auth).status_code == 204


def test_varian_produk_valid_dan_image_url_kembali_dalam_camel_case(client, auth):
    product = _draft(client) | {
        "sku": "VARIANT-1",
        "variants": [{"name": " Hitam Doff ", "hex": "#111111", "color": "hitam", "imageUrl": "/images/black.jpg"}],
    }
    response = client.post("/api/admin/frames", json=product, headers=auth)

    assert response.status_code == 201
    assert response.json()["variants"] == [{
        "name": "Hitam Doff",
        "hex": "#111111",
        "color": "hitam",
        "imageUrl": "/images/black.jpg",
    }]
    assert client.delete(f"/api/admin/frames/{response.json()['id']}", headers=auth).status_code == 204
