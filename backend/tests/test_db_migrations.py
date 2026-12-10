from sqlalchemy import create_engine, inspect

from app.db import drop_legacy_analytics_table


def test_drop_legacy_analytics_table_is_idempotent():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE TABLE analytics_events (id INTEGER PRIMARY KEY, event_type VARCHAR(40))"
        )

    drop_legacy_analytics_table(engine)
    drop_legacy_analytics_table(engine)

    assert not inspect(engine).has_table("analytics_events")
    engine.dispose()
