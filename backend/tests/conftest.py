"""Environment tes: diatur SEKALI sebelum modul app diimpor (database + folder upload sementara)."""
import os
import tempfile

_tmp_dir = tempfile.TemporaryDirectory(prefix="pea-tests-")
_tmp = _tmp_dir.name
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["UPLOAD_DIR"] = f"{_tmp}/uploads"
os.environ["ADMIN_EMAIL"] = "admin@eyeframe.id"
os.environ["ADMIN_PASSWORD"] = "admin123"
os.environ["JWT_SECRET"] = "secret-khusus-tes"
os.environ["FACE_MODEL_DIR"] = f"{_tmp}/tidak-ada"  # sengaja tidak ada: tes memakai model tiruan
os.environ["FACE_PRELOAD"] = "false"


def pytest_sessionfinish(session, exitstatus):
    from app.db import engine

    engine.dispose()
    _tmp_dir.cleanup()
