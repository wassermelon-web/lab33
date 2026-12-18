import pytest

from models import IntervalWorkout, Workout
from storage import Storage

HEADER = "date,kind,duration,distance,notes,intervals\n"


@pytest.mark.parametrize("data", [
    [],
    [Workout("2026-11-01", "бег", 30, 5.0, "ок")],
    [Workout("2026-11-01", "йога", 20),
     IntervalWorkout("2026-11-02", "бег", 30, 5.0, intervals=5)],
])
def test_save_load(tmp_path, data):
    storage = Storage(tmp_path / "workouts.csv")
    storage.save(data)
    loaded = storage.load()
    assert [(type(w), vars(w)) for w in loaded] == [(type(w), vars(w)) for w in data]


def test_missing_file(tmp_path):
    assert Storage(tmp_path / "no.csv").load() == []


def test_old_format(tmp_path):
    path = tmp_path / "workouts.csv"
    path.write_text("date,kind,duration,distance,notes\n2026-11-01,бег,30,0.0,\n",
                    encoding="utf-8")
    assert str(Storage(path).load()[0]) == "2026-11-01: бег — 30 мин, 0.0 км"


@pytest.mark.parametrize("text", [
    "a,b,c\n1,2,3\n",
    HEADER + "2026-11-01,бег,abc,5,,\n",
    HEADER + "2026-11-01,бег,30\n",
    HEADER + "2026-11-01,бег,30,5,,,лишнее\n",
    HEADER + "вчера,бег,30,5,,\n",
    HEADER + "2026-11-01,бег,-1,5,,\n",
    HEADER + "2026-11-01,бег,30,5,,0\n",
])
def test_bad_csv(tmp_path, text):
    path = tmp_path / "workouts.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        Storage(path).load()
