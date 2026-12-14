import os
import re
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from sqlalchemy import DateTime, create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def drop_legacy_analytics_table(database_engine: Engine) -> None:
    with database_engine.begin() as connection:
        connection.exec_driver_sql("DROP TABLE IF EXISTS analytics_events")


def ensure_product_submitted_at(database_engine: Engine) -> None:
    if "products" not in inspect(database_engine).get_table_names():
        return

    columns = {column["name"] for column in inspect(database_engine).get_columns("products")}
    if "submitted_at" in columns:
        return

    column_type = DateTime(timezone=True).compile(dialect=database_engine.dialect)
    with database_engine.begin() as connection:
        connection.exec_driver_sql(f"ALTER TABLE products ADD COLUMN submitted_at {column_type}")
        if "submitted_ago" not in columns:
            return

        rows = connection.execute(
            text("SELECT id, submitted_ago FROM products WHERE submitted_ago IS NOT NULL")
        ).all()
        now = datetime.now(timezone.utc)
        for product_id, submitted_ago in rows:
            match = re.fullmatch(r"\s*(\d+)\s+(menit|jam|hari)\s+lalu\s*", submitted_ago, re.IGNORECASE)
            if not match:
                continue
            amount = int(match.group(1))
            unit = match.group(2).lower()
            delta = {"menit": timedelta(minutes=amount), "jam": timedelta(hours=amount), "hari": timedelta(days=amount)}[unit]
            connection.execute(
                text("UPDATE products SET submitted_at = :submitted_at WHERE id = :id"),
                {"submitted_at": (now - delta).isoformat(), "id": product_id},
            )
