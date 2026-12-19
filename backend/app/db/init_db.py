from sqlalchemy import inspect, text
from app.db.base import Base
from app.db.session import engine

import app.models


def init_db():
    Base.metadata.create_all(bind=engine)
    # Additive migration: preserve existing criteria, mark old provenance unknown.
    with engine.begin() as conn:
        if "source_excerpt" not in {c["name"] for c in inspect(conn).get_columns("criteria")}:
            conn.execute(text("ALTER TABLE criteria ADD COLUMN source_excerpt TEXT"))


if __name__ == "__main__":
    init_db()
    print("Elucidate database tables created successfully.")