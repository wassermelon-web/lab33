from datetime import date

from generators import by_kind, total_distance, total_duration


class Workout:
    def __init__(self, date_, kind, duration, distance=0.0, notes=""):
        date.fromisoformat(date_)  # ValueError при неверной дате
        if not kind.strip():
            raise ValueError("Вид тренировки не может быть пустым")
        if duration <= 0:
            raise ValueError("Длительность должна быть больше нуля")
        if not distance >= 0:
            raise ValueError("Дистанция не может быть отрицательной")
        self.date = date_
        self.kind = kind
        self.duration = duration
        self.distance = distance
        self.notes = notes

    def stats(self):
        return {
            "duration": self.duration,
            "distance": self.distance,
            "speed": round(self.distance / (self.duration / 60), 2),  # км/ч
        }

    def __str__(self):
        text = f"{self.date}: {self.kind} — {self.duration} мин, {self.distance} км"
        if self.notes:
            text += f" ({self.notes})"
        return text


class IntervalWorkout(Workout):
    def __init__(self, date_, kind, duration, distance=0.0, notes="", intervals=1):
        super().__init__(date_, kind, duration, distance, notes)
        if intervals <= 0:
            raise ValueError("Число интервалов должно быть больше нуля")
        self.intervals = intervals

    def stats(self):
        return {
            "duration": self.duration,
            "distance": self.distance,
            "intervals": self.intervals,
            "interval_duration": round(self.duration / self.intervals, 2),
        }

    def __str__(self):
        return f"{super().__str__()}, интервалов: {self.intervals}"


class TrainingLog:
    def __init__(self, workouts=()):
        self._workouts = list(workouts)

    @property
    def workouts(self):
        """Копия списка только для чтения."""
        return tuple(self._workouts)

    @property
    def total_duration(self):
        return total_duration(self._workouts)

    @property
    def total_distance(self):
        return total_distance(self._workouts)

    def add(self, workout):
        self._workouts.append(workout)

    def delete(self, number):
        """Удаляет тренировку по номеру (с 1) и возвращает её."""
        if not 1 <= number <= len(self._workouts):
            raise IndexError("Нет тренировки с таким номером")
        return self._workouts.pop(number - 1)

    def filter_by_kind(self, kind):
        return list(by_kind(self._workouts, kind))

    def stats(self):
        return {
            "count": len(self._workouts),
            "duration": self.total_duration,
            "distance": self.total_distance,
        }
