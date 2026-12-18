def by_kind(workouts, kind):
    return (w for w in workouts if w.kind == kind)


def longer_than(workouts, n):
    return (w for w in workouts if w.duration > n)


def all_dates(workouts):
    return (w.date for w in workouts)


def total_duration(workouts):
    return sum(w.duration for w in workouts)


def total_distance(workouts):
    return sum(w.distance for w in workouts)
