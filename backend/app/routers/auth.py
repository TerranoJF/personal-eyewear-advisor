import os
from datetime import datetime, timezone
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2.id_token import verify_oauth2_token
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import UserAccount
from ..schemas import GoogleLoginIn, GoogleLoginOut, UserAccountOut
from ..security import create_token, current_user

router = APIRouter(prefix="/api/auth")


def _verify_google_credential(credential: str) -> dict:
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    if not client_id:
        raise HTTPException(503, "Login Google belum dikonfigurasi di backend.")
    try:
        return verify_oauth2_token(credential, GoogleRequest(), audience=client_id)
    except (ValueError, GoogleAuthError) as exc:
        raise HTTPException(401, "Token Google tidak valid atau sudah kedaluwarsa.") from exc


def _user_out(user: UserAccount) -> UserAccountOut:
    expiry = user.premium_until
    if expiry is not None and expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    is_pro = expiry is not None and expiry > datetime.now(timezone.utc)
    return UserAccountOut(
        id=user.id,
        name=user.name,
        email=user.email,
        picture=user.picture,
        plan="pro" if is_pro else "free",
        premium_until=expiry if is_pro else None,
    )


def _google_picture(value: object) -> str | None:
    if not isinstance(value, str) or len(value) > 1000:
        return None
    try:
        parsed = urlsplit(value)
    except ValueError:
        return None
    host = parsed.hostname or ""
    if parsed.scheme == "https" and (host == "googleusercontent.com" or host.endswith(".googleusercontent.com")):
        return value
    return None


@router.post("/google", response_model=GoogleLoginOut)
def google_login(data: GoogleLoginIn, db: Session = Depends(get_db)):
    claims = _verify_google_credential(data.credential)
    google_sub = claims.get("sub")
    email = claims.get("email")
    if (
        not isinstance(google_sub, str)
        or not google_sub
        or len(google_sub) > 255
        or not isinstance(email, str)
        or not email
        or len(email) > 320
        or claims.get("email_verified") is not True
    ):
        raise HTTPException(401, "Akun Google belum memiliki email terverifikasi.")
    display_name = claims.get("name")
    if not isinstance(display_name, str) or not display_name.strip():
        display_name = email.split("@", 1)[0]
    picture = _google_picture(claims.get("picture"))

    user = db.query(UserAccount).filter_by(google_sub=google_sub).first()
    if user is None:
        user = UserAccount(
            google_sub=google_sub,
            email=email,
            name=display_name[:200],
            picture=picture,
        )
        db.add(user)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            user = db.query(UserAccount).filter_by(google_sub=google_sub).first()
            if user is None:
                raise HTTPException(409, "Akun Google tidak dapat dibuat. Silakan coba lagi.")
    else:
        user.email = email
        user.name = display_name[:200]
        user.picture = picture
        db.commit()

    db.refresh(user)
    return GoogleLoginOut(
        access_token=create_token(str(user.id), role="user"),
        user=_user_out(user),
    )


@router.get("/me", response_model=UserAccountOut)
def get_current_user(user: UserAccount = Depends(current_user)):
    return _user_out(user)
