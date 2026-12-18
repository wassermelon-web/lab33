import csv
import os

from models import IntervalWorkout, Workout

OLD_FIELDS = ["date", "kind", "duration", "distance", "notes"]
FIELDS = OLD_FIELDS + ["intervals"]


class Storage:
    def __init__(self, path="workouts.csv"):
        self.path = path

    def save(self, workouts):
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for w in workouts:
                row = {name: getattr(w, name) for name in OLD_FIELDS}
                row["intervals"] = getattr(w, "intervals", "")
                writer.writerow(row)

    def load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            if reader.fieldnames not in (FIELDS, OLD_FIELDS):
                raise ValueError("Неверные заголовки CSV")
            workouts = []
            for row in reader:
                try:
                    workouts.append(self._parse(row))
                except (ValueError, TypeError):
                    raise ValueError(f"Битая строка {reader.line_num}")
        return workouts

    @staticmethod
    def _parse(row):

        if None in row or None in row.values():
            raise ValueError("Неверное число столбцов")
        args = (row["date"], row["kind"], int(row["duration"]),
                float(row["distance"]), row["notes"])
        if row.get("intervals"):
            return IntervalWorkout(*args, intervals=int(row["intervals"]))
        return Workout(*args)
