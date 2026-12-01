import csv
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DailyUsageTest(unittest.TestCase):
    def test_late_session_and_replay(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            sample = project / "data" / "sample"
            sample.mkdir(parents=True)

            shutil.copy(ROOT / "pipeline.py", project / "pipeline.py")
            shutil.copy(ROOT / "data" / "sample" / "sites.csv", sample / "sites.csv")
            report_sql = (ROOT / "sql" / "daily_usage.sql").read_text(encoding="utf-8")

            def load_and_report():
                subprocess.run([sys.executable, project / "pipeline.py"], check=True)
                connection = sqlite3.connect(project / "mobile_usage.sqlite3")
                try:
                    return connection.execute(report_sql).fetchall()
                finally:
                    connection.close()

            sessions_csv = sample / "sessions.csv"
            with sessions_csv.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["session_id", "site_id", "usage_date", "usage_mb"])
                writer.writerow(["S1", "V01", "2026-12-01", 100])
                writer.writerow(["S2", "V02", "2026-12-01", 250])
                writer.writerow(["S3", "K01", "2026-12-01", 80])

            kaunas = ("2026-12-01", "Kaunas", 1, 80)
            self.assertEqual(load_and_report(), [
                kaunas,
                ("2026-12-01", "Vilnius", 2, 350),
            ])

            with sessions_csv.open("a", newline="", encoding="utf-8") as file:
                csv.writer(file).writerow(["S4", "V01", "2026-12-01", 50])

            expected = [kaunas, ("2026-12-01", "Vilnius", 3, 400)]
            self.assertEqual(load_and_report(), expected)
            self.assertEqual(load_and_report(), expected)  # Replay the same file.