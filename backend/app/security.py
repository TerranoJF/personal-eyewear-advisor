import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .db import get_db
from .models import AdminUser, UserAccount

JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-secret-change-me")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))
_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


def create_token(subject: str, role: str = "admin") -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    return jwt.encode({"sub": subject, "role": role, "exp": exp}, JWT_SECRET, algorithm="HS256")


def current_admin(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> AdminUser:
    err = HTTPException(status.HTTP_401_UNAUTHORIZED, "Tidak terautentikasi")
    if cred is None:
        raise err
    try:
        payload = jwt.decode(cred.credentials, JWT_SECRET, algorithms=["HS256"])
        if payload.get("role", "admin") != "admin":
            raise err
        email = payload["sub"]
    except jwt.PyJWTError:
        raise err
    admin = db.query(AdminUser).filter_by(email=email, is_active=True).first()
    if admin is None:
        raise err
    return admin


def current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> UserAccount:
    err = HTTPException(status.HTTP_401_UNAUTHORIZED, "Tidak terautentikasi")
    if cred is None:
        raise err
    try:
        payload = jwt.decode(cred.credentials, JWT_SECRET, algorithms=["HS256"])
        if payload.get("role") != "user":
            raise err
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise err
    user = db.get(UserAccount, user_id)
    if user is None:
        raise err
    return user
