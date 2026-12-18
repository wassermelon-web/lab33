from datetime import date
from random import choice

from generators import all_dates, longer_than
from models import IntervalWorkout, TrainingLog, Workout
from storage import Storage

HELP = """Список команд:
add <вид> <минуты> — добавить тренировку
interval <вид> <минуты> <интервалы> — добавить интервальную тренировку
delete <номер> — удалить тренировку (номер из list)
list — показать все тренировки
stats — суммарная статистика
stats <номер> — статистика одной тренировки
kind <вид> — тренировки заданного вида
long [N] — тренировки длиннее N минут (по умолчанию 30)
dates — список дат
help — показать справку
exit — выйти"""

PHRASES = [
    "У Вас все получится, Вы молодец!",
    "Продолжайте в том же духе!",
    "Успехов!",
    "Все к лучшему!",
    "Вы прекрасны!",
]

LABELS = {
    "duration": "Время, мин",
    "distance": "Дистанция, км",
    "speed": "Скорость, км/ч",
    "intervals": "Интервалов",
    "interval_duration": "Минут на интервал",
    "count": "Тренировок",
}


def to_int(text):
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"«{text}» — не целое число") from None


class App:
    def __init__(self, storage=None):
        self.storage = storage or Storage()
        self.log = None

    def run(self):
        try:
            self.log = TrainingLog(self.storage.load())
        except ValueError as e:
            # выходим, чтобы не перезаписать повреждённый файл
            print(f"Ошибка чтения {self.storage.path}: {e}. Исправьте файл.")
            return

        print("Дневник тренировок")
        while True:
            parts = input("\nВведите команду: ").split()
            name, args = (parts[0], parts[1:]) if parts else ("", [])
            if name == "exit":
                print(choice(PHRASES))
                print("До свидания!")
                break
            try:
                self.handle(name, args)
            except (ValueError, IndexError) as e:
                print(f"Ошибка: {e}")

    def handle(self, name, args):
        if name == "help":
            print(HELP)
        elif name == "list":
            self.show(self.log.workouts)
        elif name == "stats":
            if args:
                number = to_int(args[0])
                if not 1 <= number <= len(self.log.workouts):
                    raise IndexError("Нет тренировки с таким номером")
                self.show_stats(self.log.workouts[number - 1].stats())
            else:
                self.show_stats(self.log.stats())
        elif name == "kind":
            if not args:
                raise ValueError("Укажите вид: kind <вид>")
            self.show(self.log.filter_by_kind(" ".join(args)))
        elif name == "long":
            n = to_int(args[0]) if args else 30
            self.show(longer_than(self.log.workouts, n))
        elif name == "dates":
            dates = sorted(set(all_dates(self.log.workouts)))
            print("Даты:", ", ".join(dates) if dates else "записей нет")
        elif name == "add":
            if len(args) < 2:
                raise ValueError("Формат: add <вид> <минуты>")
            self.add(Workout(date.today().isoformat(),
                             " ".join(args[:-1]), to_int(args[-1])))
        elif name == "interval":
            if len(args) < 3:
                raise ValueError("Формат: interval <вид> <минуты> <интервалы>")
            self.add(IntervalWorkout(date.today().isoformat(),
                                     " ".join(args[:-2]), to_int(args[-2]),
                                     intervals=to_int(args[-1])))
        elif name == "delete":
            if len(args) != 1:
                raise ValueError("Формат: delete <номер>")
            removed = self.log.delete(to_int(args[0]))
            self.storage.save(self.log.workouts)
            print(f"Удалено: {removed}")
        else:
            print("Данная команда недоступна. Введите help.")

    def add(self, workout):
        self.log.add(workout)
        self.storage.save(self.log.workouts)
        print("Тренировка добавлена.")

    def show(self, workouts):
        # номера совпадают с номерами в полном списке
        numbers = {id(w): i for i, w in enumerate(self.log.workouts, 1)}
        found = False
        for w in workouts:
            print(f"{numbers[id(w)]}. {w}")
            found = True
        if not found:
            print("Записей нет.")

    @staticmethod
    def show_stats(stats):
        for key, value in stats.items():
            print(f"{LABELS[key]}: {value}")
