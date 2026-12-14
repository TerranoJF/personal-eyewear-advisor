import hashlib
import hmac
import logging
import os
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import PaymentOrder, UserAccount
from ..schemas import PaymentCheckoutOut
from ..security import current_user

router = APIRouter(prefix="/api/payments")
logger = logging.getLogger(__name__)

MIDTRANS_SNAP_URL = "https://app.sandbox.midtrans.com/snap/v1/transactions"
MIDTRANS_STATUS_URL = "https://api.sandbox.midtrans.com/v2/{order_id}/status"
PRO_PRICE_IDR = 25_000
PRO_DURATION_DAYS = 30


def _server_key() -> str:
    key = os.getenv("MIDTRANS_SERVER_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Pembayaran sandbox belum dikonfigurasi.")
    return key


def _midtrans_request(method: str, url: str, server_key: str, **kwargs: Any) -> httpx.Response:
    try:
        response = httpx.request(method, url, auth=(server_key, ""), timeout=15, **kwargs)
    except httpx.RequestError as exc:
        logger.warning("Midtrans request failed: %s", exc.__class__.__name__)
        raise HTTPException(502, "Tidak dapat menghubungi Midtrans. Coba lagi.") from exc
    return response


@router.post("/midtrans/checkout", response_model=PaymentCheckoutOut)
def create_checkout(
    db: Session = Depends(get_db),
    user: UserAccount = Depends(current_user),
):
    server_key = _server_key()
    order_id = f"PEA-{uuid.uuid4().hex}"
    order = PaymentOrder(order_id=order_id, user_id=user.id, amount=PRO_PRICE_IDR, status="pending")
    db.add(order)
    db.commit()

    response = _midtrans_request(
        "POST",
        MIDTRANS_SNAP_URL,
        server_key,
        headers={"Accept": "application/json"},
        json={
            "transaction_details": {"order_id": order_id, "gross_amount": PRO_PRICE_IDR},
            "item_details": [{
                "id": "pea-pro-30d",
                "price": PRO_PRICE_IDR,
                "quantity": 1,
                "name": "Personal Eyewear Advisor PRO (30 hari)",
            }],
            "customer_details": {"first_name": user.name[:50], "email": user.email},
        },
    )
    if response.status_code != 201:
        logger.warning("Midtrans Snap token request rejected with status %s", response.status_code)
        raise HTTPException(502, "Midtrans gagal membuat halaman pembayaran. Silakan coba lagi.")
    try:
        result = response.json()
    except ValueError as exc:
        raise HTTPException(502, "Respons Midtrans tidak valid.") from exc
    if not isinstance(result, dict):
        raise HTTPException(502, "Respons Midtrans tidak valid.")
    token = result.get("token")
    if not isinstance(token, str) or not token:
        raise HTTPException(502, "Midtrans tidak mengembalikan token pembayaran.")
    return PaymentCheckoutOut(
        order_id=order_id,
        snap_token=token,
        amount=PRO_PRICE_IDR,
        duration_days=PRO_DURATION_DAYS,
    )


def _matches_signature(notification: dict[str, Any], server_key: str) -> bool:
    order_id = notification.get("order_id")
    status_code = notification.get("status_code")
    gross_amount = notification.get("gross_amount")
    signature = notification.get("signature_key")
    if not all(isinstance(value, str) and value for value in (order_id, status_code, gross_amount, signature)):
        return False
    expected = hashlib.sha512(f"{order_id}{status_code}{gross_amount}{server_key}".encode()).hexdigest()
    return hmac.compare_digest(signature, expected)


def _valid_amount(value: object, expected: int) -> bool:
    try:
        return Decimal(str(value)) == Decimal(expected)
    except (InvalidOperation, ValueError):
        return False


def _transaction_status(order_id: str, server_key: str) -> dict[str, Any]:
    response = _midtrans_request(
        "GET",
        MIDTRANS_STATUS_URL.format(order_id=order_id),
        server_key,
        headers={"Accept": "application/json"},
    )
    if response.status_code != 200:
        logger.warning("Midtrans status request returned %s for an order", response.status_code)
        raise HTTPException(503, "Status pembayaran belum dapat diverifikasi. Midtrans akan mengirim ulang notifikasi.")
    try:
        payload = response.json()
    except ValueError as exc:
        raise HTTPException(503, "Respons status pembayaran dari Midtrans tidak valid.") from exc
    if not isinstance(payload, dict) or payload.get("order_id") != order_id:
        raise HTTPException(503, "Status transaksi tidak cocok dengan pesanan.")
    return payload


def _apply_transaction_status(order: PaymentOrder, status: dict[str, Any], db: Session) -> str:
    if status.get("status_code") != "200" or not _valid_amount(status.get("gross_amount"), order.amount):
        raise HTTPException(409, "Jumlah atau status transaksi tidak cocok dengan pesanan.")
    if status.get("currency", "IDR") != "IDR":
        raise HTTPException(409, "Mata uang transaksi tidak cocok dengan pesanan.")

    transaction_status = str(status.get("transaction_status", "")).lower()
    if transaction_status in {"settlement", "capture"} and str(status.get("fraud_status", "")).lower() == "accept":
        now = datetime.now(timezone.utc)
        transaction_id = status.get("transaction_id")
        updated = (
            db.query(PaymentOrder)
            .filter(PaymentOrder.id == order.id, PaymentOrder.paid_at.is_(None))
            .update(
                {
                    PaymentOrder.status: "paid",
                    PaymentOrder.paid_at: now,
                    PaymentOrder.midtrans_transaction_id: transaction_id if isinstance(transaction_id, str) else None,
                },
                synchronize_session=False,
            )
        )
        if not updated:
            db.rollback()
            return "paid"
        user = db.get(UserAccount, order.user_id)
        if user is None:
            db.rollback()
            raise HTTPException(409, "Akun pemilik pesanan tidak ditemukan.")
        expiry = user.premium_until
        if expiry is not None and expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        start = max(now, expiry) if expiry is not None else now
        user.premium_until = start + timedelta(days=PRO_DURATION_DAYS)
        db.commit()
        return "paid"

    if order.paid_at is not None:
        return "paid"
    if transaction_status in {"pending", "authorize"}:
        order.status = "pending"
    elif transaction_status in {"deny", "cancel", "expire", "failure", "refund", "partial_refund", "chargeback"}:
        order.status = transaction_status
    db.commit()
    return order.status


@router.post("/midtrans/notification")
def midtrans_notification(
    notification: dict[str, Any],
    db: Session = Depends(get_db),
):
    server_key = _server_key()
    if not _matches_signature(notification, server_key):
        raise HTTPException(401, "Signature notifikasi Midtrans tidak valid.")

    order_id = notification["order_id"]
    order = db.query(PaymentOrder).filter_by(order_id=order_id).first()
    if order is None:
        logger.warning("Received a valid Midtrans notification for an unknown order")
        return {"status": "ignored"}

    status = _transaction_status(order_id, server_key)
    return {"status": _apply_transaction_status(order, status, db)}


@router.post("/midtrans/orders/{order_id}/sync")
def sync_order_status(
    order_id: str,
    db: Session = Depends(get_db),
    user: UserAccount = Depends(current_user),
):
    order = db.query(PaymentOrder).filter_by(order_id=order_id, user_id=user.id).first()
    if order is None:
        raise HTTPException(404, "Pesanan tidak ditemukan.")
    if order.paid_at is not None:
        return {"status": "paid"}
    status = _transaction_status(order.order_id, _server_key())
    return {"status": _apply_transaction_status(order, status, db)}
