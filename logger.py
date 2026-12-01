import csv
from datetime import datetime
from pathlib import Path
from time import monotonic

from config import ALERT_THRESHOLD_DB, LOG_FILE


class NoiseLogger:
    FIELDS = ("idobelyeg", "db", "dominans_hz", "legerosebb_sav")

    def __init__(self, path=LOG_FILE, threshold_db=ALERT_THRESHOLD_DB):
        self.path = Path(path)
        self.threshold_db = threshold_db
        self.last_logged = None

    def log_if_alert(self, measurement):
        if measurement.db <= self.threshold_db:
            return False
        now = monotonic()
        if self.last_logged is not None and now - self.last_logged < 1.0:
            return False

        with self.path.open("a", newline="", encoding="ascii") as file:
            writer = csv.writer(file)
            if file.tell() == 0:
                writer.writerow(self.FIELDS)
            writer.writerow((
                datetime.now().astimezone().isoformat(timespec="milliseconds"),
                f"{measurement.db:.2f}",
                f"{measurement.dominant_hz:.2f}",
                measurement.strongest_band,
            ))
        self.last_logged = now
        return True
