"""Which muscles each exercise trains, for counting weekly sets per muscle.

A primary muscle counts the full set (1.0); a helper muscle counts half (0.5), the usual
convention in hypertrophy research. An exercise that isn't listed here can't be counted,
so the inspector rejects it: add it below first.
"""

# The muscles the VOLUME and FREQUENCY rules are checked on.
MAJOR = ("chest", "back", "shoulders", "biceps", "triceps", "quads", "hamstrings")

EXERCISES: dict[str, dict[str, float]] = {
    # chest
    "Bench Press (Barbell)": {"chest": 1, "triceps": .5, "shoulders": .5},
    "Incline Bench Press (Dumbbell)": {"chest": 1, "shoulders": .5, "triceps": .5},
    "Incline Bench Press (Smith Machine)": {"chest": 1, "shoulders": .5, "triceps": .5},
    "Incline Chest Press (Plate Loaded)": {"chest": 1, "shoulders": .5, "triceps": .5},
    "Incline Chest Press (Machine)": {"chest": 1, "shoulders": .5, "triceps": .5},
    "Chest Press (Machine)": {"chest": 1, "triceps": .5},
    "Chest Fly": {"chest": 1},
    "Triceps Dip": {"triceps": 1, "chest": .5},
    # shoulders
    "Overhead Press (Dumbbell)": {"shoulders": 1, "triceps": .5},
    "Shoulder Press (Machine)": {"shoulders": 1, "triceps": .5},
    "Lateral Raise (Cable)": {"shoulders": 1},
    "Lateral Raise (Dumbbell)": {"shoulders": 1},
    "Reverse Fly (Machine)": {"shoulders": 1, "back": .5},
    # back
    "Pull Up": {"back": 1, "biceps": .5},
    "T Bar Row": {"back": 1, "biceps": .5},
    "Seated Row (Machine)": {"back": 1, "biceps": .5},
    "Seated Row (Cable)": {"back": 1, "biceps": .5},
    "Lat Pulldown (Cable)": {"back": 1, "biceps": .5},
    "Lat Pull Down Narrow Grip": {"back": 1, "biceps": .5},
    "Pull Overs": {"back": 1},
    # arms
    "Bicep Curl (Dumbbell)": {"biceps": 1},
    "Bicep Curl (Cable)": {"biceps": 1},
    "Bicep Curl (Machine)": {"biceps": 1},
    "Hammer Curl (Dumbbell)": {"biceps": 1},
    "Hammer Curl (Cable)": {"biceps": 1},
    "Preacher curl (Plate Loaded)": {"biceps": 1},
    "Triceps Extension (Cable)": {"triceps": 1},
    "Triceps Extension": {"triceps": 1},
    # legs
    "Leg Press": {"quads": 1, "glutes": .5},
    "Seated Leg Press (Machine)": {"quads": 1, "glutes": .5},
    "Leg Extension (Machine)": {"quads": 1},
    "Bulgarian Split Squat (Dumbbell)": {"quads": 1, "glutes": 1},
    "Lying Leg Curl (Machine)": {"hamstrings": 1},
    "Seated Leg Curl (Machine)": {"hamstrings": 1},
    "Standing Calf Raise (Dumbbell)": {"calves": 1},
    # core
    "Crunch (Machine)": {"abs": 1},
    "Leg Raise": {"abs": 1},
    "Farmers Walk": {"forearms": 1},
}

LEG_MUSCLES = ("quads", "hamstrings")


def muscles_of(exercise: str) -> dict[str, float] | None:
    return EXERCISES.get(exercise)


def is_leg_exercise(exercise: str) -> bool:
    m = EXERCISES.get(exercise) or {}
    return any(m.get(x, 0) >= 1 for x in LEG_MUSCLES)
