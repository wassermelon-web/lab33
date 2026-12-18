import pytest

from generators import all_dates, longer_than
from models import IntervalWorkout, TrainingLog, Workout


def make_data():
    return [
        Workout("2026-11-01", "бег", 30, 5.0),
        Workout("2026-11-02", "плавание", 45, 1.5),
        IntervalWorkout("2026-11-03", "бег", 60, 10.0, intervals=6),
    ]


@pytest.mark.parametrize("workout, expected", [
    (Workout("2026-11-01", "бег", 30, 5.0),
     "2026-11-01: бег — 30 мин, 5.0 км"),
    (Workout("2026-11-01", "йога", 20, notes="ок"),
     "2026-11-01: йога — 20 мин, 0.0 км (ок)"),
    (IntervalWorkout("2026-11-01", "бег", 30, 5.0, intervals=3),
     "2026-11-01: бег — 30 мин, 5.0 км, интервалов: 3"),
])
def test_str(workout, expected):
    assert str(workout) == expected


@pytest.mark.parametrize("workout, expected", [
    (Workout("2026-11-01", "бег", 30, 5.0),
     {"duration": 30, "distance": 5.0, "speed": 10.0}),
    (IntervalWorkout("2026-11-01", "бег", 30, 5.0, intervals=4),
     {"duration": 30, "distance": 5.0, "intervals": 4, "interval_duration": 7.5}),
])
def test_workout_stats(workout, expected):
    assert workout.stats() == expected


@pytest.mark.parametrize("count", [0, 1, 3])
def test_add(count):
    log = TrainingLog()
    data = make_data()[:count]
    for w in data:
        log.add(w)
    assert log.workouts == tuple(data)


@pytest.mark.parametrize("number", [1, 2, 3])
def test_delete(number):
    data = make_data()
    log = TrainingLog(data)
    assert log.delete(number) is data[number - 1]
    assert log.workouts == tuple(data[:number - 1] + data[number:])


@pytest.mark.parametrize("number", [0, -1, 4])
def test_delete_wrong_number(number):
    log = TrainingLog(make_data())
    with pytest.raises(IndexError):
        log.delete(number)
    assert len(log.workouts) == 3


@pytest.mark.parametrize("size, expected", [
    (0, {"count": 0, "duration": 0, "distance": 0}),
    (1, {"count": 1, "duration": 30, "distance": 5.0}),
    (3, {"count": 3, "duration": 135, "distance": 16.5}),
])
def test_log_stats(size, expected):
    assert TrainingLog(make_data()[:size]).stats() == expected


def test_workouts_read_only():
    log = TrainingLog(make_data())
    with pytest.raises(AttributeError):
        log.workouts = []
    with pytest.raises(AttributeError):
        log.workouts.append(None)


@pytest.mark.parametrize("kind, expected", [("бег", 2), ("плавание", 1), ("йога", 0)])
def test_filter_by_kind(kind, expected):
    assert len(TrainingLog(make_data()).filter_by_kind(kind)) == expected


@pytest.mark.parametrize("n, expected", [(0, 3), (30, 2), (45, 1), (60, 0)])
def test_longer_than(n, expected):
    assert len(list(longer_than(make_data(), n))) == expected


def test_all_dates():
    assert list(all_dates(make_data())) == ["2026-11-01", "2026-11-02", "2026-11-03"]
