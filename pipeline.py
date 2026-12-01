import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITES_CSV = ROOT / "data" / "sample" / "sites.csv"
DATABASE = ROOT / "mobile_usage.sqlite3"


def main():
    with SITES_CSV.open(encoding="utf-8-sig", newline="") as source:
        sites = list(csv.DictReader(source))

    connection = sqlite3.connect(DATABASE)
    try:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sites (
                    site_id TEXT PRIMARY KEY,
                    city TEXT NOT NULL
                )
            """)
            connection.executemany("""
                INSERT INTO sites (site_id, city)
                VALUES (:site_id, :city)
                ON CONFLICT(site_id) DO UPDATE SET city = excluded.city
            """, sites)

        for site_id, city in connection.execute(
            "SELECT site_id, city FROM sites ORDER BY site_id"
        ):
            print(site_id, city)
    finally:
        connection.close()


if __name__ == "__main__":
    main()