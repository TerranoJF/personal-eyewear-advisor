import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

load_dotenv()

from . import models  # noqa: E402,F401
from .db import Base, engine  # noqa: E402
from .images import upload_dir  # noqa: E402
from .routers import admin, public  # noqa: E402
from .seed import run as seed  # noqa: E402


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    seed()
    yield


app = FastAPI(title="Personal Eyewear Advisor API", version="0.1.0", lifespan=lifespan)

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

upload_dir().mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=upload_dir()), name="media")  # foto produk

app.include_router(public.router)
app.include_router(admin.router)
