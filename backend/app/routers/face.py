import logging
from dataclasses import asdict

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from .. import face_analysis as fa
from .. import images as imgs
from ..db import get_db
from ..models import AdvisorSession
from ..schemas import FaceResultOut

router = APIRouter(prefix="/api/face")
log = logging.getLogger("face")


@router.get("/status")
def face_status():
    """Frontend memakai ini untuk memilih: analisis otomatis atau pilih bentuk wajah manual."""
    ok, reason = fa.status()
    return {"available": ok, "reason": reason}


@router.post("/analyze", response_model=FaceResultOut)
def analyze(file: UploadFile = File(...), session_id: str | None = Form(None), db: Session = Depends(get_db)):
    """Pre-check + analisis bentuk wajah dari satu foto (UC-01 dan UC-03).
    Foto diproses di memori dan tidak disimpan; hanya hasilnya (bentuk + keyakinan) yang bisa dicatat di sesi."""
    raw = file.file.read(imgs.MAX_BYTES + 1)
    try:
        photo = imgs.process_user_photo(raw)
    except imgs.ImageError as e:
        raise HTTPException(e.status, str(e))
    try:
        result = fa.get_analyzer().analyze(photo)
    except fa.FaceAnalysisError as e:
        raise HTTPException(e.status, str(e))
    except Exception:  # kegagalan tak terduga di mediapipe/sklearn jangan membuat API crash (NFR-02)
        log.exception("Analisis wajah gagal")
        raise HTTPException(503, "Layanan analisis wajah gagal memproses foto. Coba lagi atau pilih bentuk wajah manual.")

    if session_id:
        s = db.get(AdvisorSession, session_id)
        if s is not None:
            s.face_attrs = {"face_shape": result.face_shape, "confidence": result.confidence}
            db.commit()
    return FaceResultOut(**asdict(result))
