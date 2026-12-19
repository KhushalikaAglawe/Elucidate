"""Back up the configured local SQLite database without changing its contents.
Run from backend: python -m scripts.backup_db
"""
import sqlite3
from datetime import datetime
from pathlib import Path
from sqlalchemy.engine import make_url
from app.core.config import DATABASE_URL

def main():
    url = make_url(DATABASE_URL)
    if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        raise SystemExit("Expected a persistent SQLite database; no backup created.")
    source = Path(url.database).resolve()
    if not source.is_file():
        raise SystemExit(f"No database exists at {source}; no backup needed for first run.")
    folder = Path.home() / "Elucidate_private_backups"
    folder.mkdir(mode=0o700, exist_ok=True)
    target = folder / f"elucidate-{datetime.now():%Y%m%d-%H%M%S-%f}.db"
    fd = target.open("xb")
    fd.close()
    target.chmod(0o600)
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as original, sqlite3.connect(target) as backup:
        original.backup(backup)
        if backup.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise RuntimeError("Backup integrity check failed")
    print("Private database backup:", target)

if __name__ == "__main__":
    main()
