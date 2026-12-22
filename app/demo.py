"""Demo mode: a public, safe version of the app filled with a fictional athlete's data.

Turn it on with DEMO_MODE=true. Then:
- On start, an empty database is filled with 8 weeks of made-up (but realistic) data:
  lifts, runs, sleep, HRV, Body Battery and weigh-ins. Nothing here is a real person's data.
- Buttons that reach outside services (Garmin sync, the AI coach, watch sync, food AI,
  backups) answer "disabled in the demo" instead of running.

The numbers are generated from a fixed random seed, so every fresh demo looks the same.
"""

import json
import os
import random
from datetime import date, datetime, timedelta, timezone

# POST endpoints that would call Garmin, Claude, intervals.icu or cloud storage.
BLOCKED_PREFIXES = (
    "/api/sync",
    "/api/watch/test",
    "/api/watch/send",
    "/api/coach/review",
    "/api/coach/ask",
    "/api/food/label",
    "/api/food/photo",
    "/api/food/voice",
    "/api/food/barcode",
    "/api/strong/import-download",
    "/api/backup",
    "/api/push/test",
)

WEEKS = 8

# Weekly layout (index 0 = Sunday), matching the seed plan. "show" = chance the athlete
# actually does the session: legs get skipped a lot, which the coach should call out.
SESSIONS = {
    0: ("Legs A", 0.45),
    1: ("Push A", 0.85),
    2: ("Pull A", 0.8),
    3: ("Push B", 0.7),
    4: ("Pull B", 0.75),
    5: ("Legs B", 0.2),
}

# exercise: (start weight kg, weekly gain kg, reps low, reps high, sets)
EXERCISES = {
    "Legs A": {"Seated Leg Press (Machine)": (95, 2.5, 8, 12, 3), "Seated Leg Curl (Machine)": (50, 1.25, 10, 12, 3),
               "Leg Extension (Machine)": (60, 1.25, 10, 12, 3), "Crunch (Machine)": (40, 0, 12, 15, 3)},
    "Push A": {"Bench Press (Barbell)": (85, 0, 5, 8, 4), "Overhead Press (Dumbbell)": (22.5, 0.3, 8, 10, 3),
               "Chest Fly": (65, 1.25, 10, 12, 3), "Lateral Raise (Cable)": (10, 0.3, 12, 15, 3)},
    "Pull A": {"Pull Up": (10, 0.6, 6, 8, 3), "T Bar Row": (42.5, 0.6, 8, 10, 3),
               "Hammer Curl (Cable)": (22.5, 0.3, 10, 12, 3), "Bicep Curl (Dumbbell)": (14, 0.3, 10, 12, 3)},
    "Push B": {"Incline Bench Press (Dumbbell)": (26, 0.3, 8, 10, 3), "Shoulder Press (Machine)": (55, 1.25, 8, 10, 3),
               "Triceps Dip": (5, 0.6, 8, 10, 3), "Triceps Extension (Cable)": (27.5, 0.6, 10, 12, 3)},
    "Pull B": {"Lat Pull Down Narrow Grip": (70, 1.25, 8, 10, 3), "Seated Row (Machine)": (80, 1.25, 8, 10, 3),
               "Preacher curl (Plate Loaded)": (15, 0.3, 8, 12, 3), "Reverse Fly (Machine)": (35, 0.6, 12, 15, 3)},
    "Legs B": {"Leg Press": (70, 2.5, 10, 12, 3), "Lying Leg Curl (Machine)": (42.5, 1.25, 10, 12, 3)},
}


def is_demo() -> bool:
    return os.getenv("DEMO_MODE", "").strip().lower() in ("1", "true", "yes", "on")


def is_blocked(method: str, path: str) -> bool:
    return method == "POST" and path.startswith(BLOCKED_PREFIXES)


def _round_to(x: float, step: float) -> float:
    return round(round(x / step) * step, 2)


def seed(conn, today: date | None = None) -> bool:
    """Fill an empty database with demo data. Returns False if data was already there."""
    if conn.execute("SELECT 1 FROM strong_sets LIMIT 1").fetchone():
        return False
    today = today or date.today()
    rng = random.Random(42)
    now = datetime.now().isoformat(timespec="seconds")
    start = today - timedelta(days=WEEKS * 7)
    weight = 71.8

    for i in range(WEEKS * 7 + 1):        # + 1: include last night (today)
        d = start + timedelta(days=i)
        ds = d.isoformat()
        week = i // 7
        dow = (d.weekday() + 1) % 7        # 0 = Sunday

        # --- recovery: chronically low HRV, a few short nights -------------------------
        short_night = rng.random() < 0.12
        sleep_s = int((rng.uniform(3.2, 4.5) if short_night else rng.uniform(6.4, 8.1)) * 3600)
        conn.execute(
            "INSERT INTO garmin_sleep (date, sleep_s, deep_s, light_s, rem_s, awake_s, sleep_score, avg_hr, avg_stress, raw, synced_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (ds, sleep_s, int(sleep_s * .18), int(sleep_s * .55), int(sleep_s * .22), int(sleep_s * .05),
             rng.randint(38, 55) if short_night else rng.randint(66, 88), rng.uniform(50, 56), rng.uniform(18, 30), "{}", now))
        hrv = rng.randint(52, 62) if rng.random() < 0.8 else rng.randint(63, 72)
        status = "LOW" if hrv < 63 else "BALANCED"
        conn.execute("INSERT INTO garmin_hrv (date, last_night_avg, weekly_avg, status, raw, synced_at) VALUES (?,?,?,?,?,?)",
                     (ds, hrv, hrv + rng.randint(-3, 3), status, "{}", now))
        bb_max = rng.randint(40, 60) if short_night else rng.randint(68, 92)
        conn.execute(
            "INSERT INTO garmin_daily (date, resting_hr, steps, stress_avg, stress_max, bb_min, bb_max, bb_charged, bb_drained, calories_total, raw, synced_at)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (ds, rng.randint(50, 56), rng.randint(6000, 14000), rng.randint(22, 38), rng.randint(80, 99),
             rng.randint(12, 30), bb_max, rng.randint(40, 70), rng.randint(50, 75), rng.randint(2300, 3100), "{}", now))

        # --- weigh-ins: flat weight, the classic "not eating enough" signal ----------------
        if rng.random() < 0.6:
            weight += rng.uniform(-0.3, 0.3) + (0.01 if week > 4 else 0)
            conn.execute("INSERT INTO bodyweight (date, weight_kg, logged_at) VALUES (?,?,?)",
                         (ds, round(weight, 1), f"{ds}T06:30:00"))

        if d >= today:
            continue

        # --- lifting ---------------------------------------------------------------------
        if dow in SESSIONS:
            name, show = SESSIONS[dow]
            if rng.random() < show:
                started = f"{ds} {rng.choice(['07:30', '13:15', '18:40'])}:00"
                for ex, (w0, gain, lo, hi, sets) in EXERCISES[name].items():
                    w = _round_to(w0 + gain * week, 1.25 if w0 < 30 else 2.5)
                    for s in range(1, sets + 1):
                        reps = max(lo - 1, hi - (s - 1) - rng.randint(0, 2))
                        conn.execute(
                            "INSERT INTO strong_sets (date, workout_start, workout_name, exercise, set_order, weight_kg, reps, rpe)"
                            " VALUES (?,?,?,?,?,?,?,NULL)", (ds, started, name, ex, str(s), w, reps))

        # --- runs: easy run on Tuesday, tempo on Wednesday (both run too hard) ------------
        run = {2: ("easy", 0.75), 3: ("tempo", 0.5)}.get(dow)
        if run and rng.random() < run[1]:
            kind = run[0]
            km = rng.uniform(4.5, 6.0) if kind == "easy" else rng.uniform(5.0, 6.5)
            pace_s = rng.uniform(330, 360) if kind == "easy" else rng.uniform(290, 310)   # sec per km
            avg_hr = rng.uniform(158, 166) if kind == "easy" else rng.uniform(176, 183)
            zones = [60, 240, 900, 700, 120] if kind == "easy" else [30, 120, 300, 900, 400]
            raw = {f"hrTimeInZone_{z + 1}": s for z, s in enumerate(zones)}
            raw.update(averageRunningCadenceInStepsPerMinute=rng.uniform(164, 172),
                       aerobicTrainingEffect=round(rng.uniform(2.8, 3.8), 1),
                       anaerobicTrainingEffect=round(rng.uniform(0.5, 2.2), 1))
            conn.execute(
                "INSERT INTO garmin_activities (activity_id, date, start_local, type_key, name, distance_m, duration_s, avg_speed_mps, avg_hr, max_hr, calories, raw, synced_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (900000 + i, ds, f"{ds} 19:10:00", "running", f"{kind.title()} run", km * 1000, km * pace_s,
                 1000 / pace_s, avg_hr, avg_hr + rng.uniform(8, 15), km * 70, json.dumps(raw), now))

    conn.execute("INSERT OR REPLACE INTO sync_state (source, last_synced_date, last_run_at) VALUES ('garmin', ?, ?)",
                 ((today - timedelta(days=1)).isoformat(), datetime.now(timezone.utc).isoformat(timespec="seconds")))
    conn.commit()
    return True
