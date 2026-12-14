import logging
import os
import threading
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

load_dotenv()

from . import models  # noqa: E402,F401
from .db import Base, drop_legacy_analytics_table, ensure_product_submitted_at, engine  # noqa: E402
from .images import upload_dir  # noqa: E402
from .routers import admin, auth, face, payments, public  # noqa: E402
from .seed import run as seed  # noqa: E402


def _preload_face_model():
    """Muat model wajah (impor torch + bobot CNN) di thread terpisah supaya server tetap cepat start."""
    from .face_analysis import status

    ok, reason = status()
    logging.getLogger("face").info("Model analisis wajah: %s", "siap" if ok else f"belum tersedia ({reason})")


@asynccontextmanager
async def lifespan(_: FastAPI):
    drop_legacy_analytics_table(engine)
    Base.metadata.create_all(engine)
    ensure_product_submitted_at(engine)
    seed()
    if os.getenv("FACE_PRELOAD", "true").lower() != "false":
        threading.Thread(target=_preload_face_model, daemon=True).start()
    yield


app = FastAPI(title="Personal Eyewear Advisor API", version="0.1.0", lifespan=lifespan)

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

upload_dir().mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=upload_dir()), name="media")  # foto produk

app.include_router(public.router)
app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(payments.router)
app.include_router(face.router)
