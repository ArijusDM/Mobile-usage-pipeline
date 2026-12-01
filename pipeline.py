import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITES_CSV = ROOT / "data" / "sample" / "sites.csv"
SESSIONS_CSV = ROOT / "data" / "sample" / "sessions.csv"
DATABASE = ROOT / "mobile_usage.sqlite3"


def read_csv(path, required_columns):
    print(f"Reading: {path}")

    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        headers = reader.fieldnames or []
        missing = [column for column in required_columns if column not in headers]

        if missing:
            raise ValueError(
                f"{path.name} is missing columns: {', '.join(missing)}. "
                f"Headers found: {headers}"
            )

        rows = list(reader)

    if not rows:
        raise ValueError(f"{path.name} has a header but no data rows.")

    print(f"  Rows read: {len(rows)}")
    return rows


def main():
    sites = read_csv(SITES_CSV, ["site_id", "city"])
    sessions = read_csv(
        SESSIONS_CSV,
        ["session_id", "site_id", "usage_date", "usage_mb"],
    )

    for line_number, session in enumerate(sessions, start=2):
        try:
            session["usage_mb"] = int(session["usage_mb"])
        except (TypeError, ValueError):
            raise ValueError(
                f"{SESSIONS_CSV.name}, line {line_number}: "
                f"usage_mb must be a whole number. Got {session['usage_mb']!r}."
            ) from None

    print(f"Database file: {DATABASE}")
    connection = sqlite3.connect(DATABASE)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sites (
                    site_id TEXT PRIMARY KEY NOT NULL,
                    city TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY NOT NULL,
                    site_id TEXT NOT NULL REFERENCES sites(site_id),
                    usage_date TEXT NOT NULL,
                    usage_mb INTEGER NOT NULL CHECK (usage_mb >= 0)
                )
            """)

            connection.executemany("""
                INSERT INTO sites (site_id, city)
                VALUES (:site_id, :city)
                ON CONFLICT(site_id) DO UPDATE SET city = excluded.city
            """, sites)

            connection.executemany("""
                INSERT INTO sessions (session_id, site_id, usage_date, usage_mb)
                VALUES (:session_id, :site_id, :usage_date, :usage_mb)
                ON CONFLICT(session_id) DO NOTHING
            """, sessions)

        session_count, total_mb = connection.execute("""
            SELECT COUNT(*), SUM(usage_mb)
            FROM sessions
        """).fetchone()

        print(f"Sessions in database: {session_count}")
        print(f"Total usage: {total_mb} MB")

    finally:
        connection.close()


if __name__ == "__main__":
    main()