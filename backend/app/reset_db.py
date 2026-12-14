import argparse

from . import models  # noqa: F401
from .db import Base, engine
from .seed import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Reset seluruh tabel dan isi ulang katalog dari seed_frames.json.")
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="wajib diberikan karena semua data di database akan dihapus",
    )
    args = parser.parse_args()
    if not args.confirm:
        parser.error("reset destruktif dibatalkan; jalankan kembali dengan --confirm")

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    run()
    print("Database berhasil di-reset dan katalog seed dimuat ulang.")


if __name__ == "__main__":
    main()
