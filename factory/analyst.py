"""Step 1 of the factory: the DATA ANALYST. Plain code, no AI.

Reads the training history and writes hard facts to a JSON file, each with an id
(F01: sets_per_week.chest = 9.2). The coach cites fact ids in its plan, and the inspector
checks every id (and any value quoted with it) against this file, so the coach can't
invent numbers.

    uv run python -m factory.analyst                  # writes factory/out/facts.json
    uv run python -m factory.analyst --db path.db     # a specific database

If the database is empty (e.g. on a fresh Islo machine), it is filled with the demo
athlete first, so the factory always has history to work from.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from app import db, demo, progress
from factory import muscles

OUT_DIR = Path(__file__).parent / "out"
WEEKS = 4                     # facts are averages over the last 4 full weeks


def analyse(conn: sqlite3.Connection, today: date) -> dict:
    since = today - timedelta(days=WEEKS * 7)
    facts: dict = {"as_of": today.isoformat(), "weeks_analysed": WEEKS}

    # --- lifting: sets and sessions per muscle per week -------------------------------------
    sets = defaultdict(float)
    sessions = defaultdict(set)
    unmapped = set()
    workouts = set()
    for r in conn.execute("SELECT date, workout_start, exercise FROM strong_sets WHERE date >= ? AND date < ?",
                          (since.isoformat(), today.isoformat())):
        workouts.add(r["workout_start"])
        m = muscles.muscles_of(r["exercise"])
        if m is None:
            unmapped.add(r["exercise"])
            continue
        for muscle, w in m.items():
            sets[muscle] += w
            if w >= 1:
                sessions[muscle].add(r["date"])
    for muscle in muscles.MAJOR:
        facts[f"sets_per_week.{muscle}"] = round(sets[muscle] / WEEKS, 1)
        facts[f"times_per_week.{muscle}"] = round(len(sessions[muscle]) / WEEKS, 1)
    facts["sessions_per_week"] = round(len(workouts) / WEEKS, 1)
    facts["unmapped_exercises"] = sorted(unmapped)

    # legs: in how many of the last 8 weeks was there any leg training?
    leg_weeks = set()
    for r in conn.execute("SELECT date, exercise FROM strong_sets WHERE date >= ?",
                          ((today - timedelta(days=56)).isoformat(),)):
        if muscles.is_leg_exercise(r["exercise"]):
            leg_weeks.add((today - date.fromisoformat(r["date"])).days // 7)
    facts["leg_weeks_of_last_8"] = len(leg_weeks)

    # stalled lifts (no new best est. 1RM in 3+ weeks)
    facts["stalled_lifts"] = [s["exercise"] for s in progress.stalled_lifts(conn, today)]

    # --- running ------------------------------------------------------------------------------
    runs = conn.execute("SELECT avg_hr, duration_s, raw FROM garmin_activities WHERE date >= ? AND type_key LIKE '%running'",
                        (since.isoformat(),)).fetchall()
    facts["runs_per_week"] = round(len(runs) / WEEKS, 1)
    hrs = [r["avg_hr"] for r in runs if r["avg_hr"]]
    facts["run_avg_hr"] = round(sum(hrs) / len(hrs)) if hrs else None
    easy = total = 0.0
    for r in runs:
        raw = json.loads(r["raw"] or "{}")
        z = [raw.get(f"hrTimeInZone_{i}") or 0 for i in range(1, 6)]
        easy += z[0] + z[1]
        total += sum(z)
    facts["run_easy_share"] = round(easy / total, 2) if total else None

    # --- body and recovery -------------------------------------------------------------------
    w = [r[0] for r in conn.execute("SELECT weight_kg FROM bodyweight WHERE date >= ? ORDER BY date",
                                    ((today - timedelta(days=56)).isoformat(),))]
    facts["bodyweight_kg"] = round(sum(w[-7:]) / len(w[-7:]), 1) if w else None
    facts["bodyweight_change_kg_8w"] = round(sum(w[-7:]) / len(w[-7:]) - sum(w[:7]) / len(w[:7]), 1) if len(w) >= 14 else None

    two_weeks = (today - timedelta(days=14)).isoformat()
    hrv = [r[0] for r in conn.execute("SELECT status FROM garmin_hrv WHERE date > ?", (two_weeks,))]
    facts["hrv_low_nights_of_last_14"] = sum(1 for s in hrv if s == "LOW")
    facts["hrv_is_low"] = facts["hrv_low_nights_of_last_14"] >= 7
    sl = [r[0] for r in conn.execute("SELECT sleep_s FROM garmin_sleep WHERE date > ?", (two_weeks,)) if r[0]]
    facts["sleep_avg_h_last_14"] = round(sum(sl) / len(sl) / 3600, 1) if sl else None
    bb = [r[0] for r in conn.execute("SELECT bb_max FROM garmin_daily WHERE date > ?", (two_weeks,)) if r[0]]
    facts["body_battery_max_avg_last_14"] = round(sum(bb) / len(bb)) if bb else None
    return facts


def numbered(facts: dict) -> dict:
    """Give every fact a short id (F01, F02...) so the coach cites ids, not sentences.
    The order is fixed by analyse(), so the same fact keeps the same id."""
    meta = {k: facts[k] for k in ("as_of", "weeks_analysed")}
    rest = [(k, v) for k, v in facts.items() if k not in meta]
    return {**meta, "facts": {f"F{i:02d}": {"name": k, "value": v} for i, (k, v) in enumerate(rest, 1)}}


def main() -> None:
    ap = argparse.ArgumentParser(description="Write the athlete's facts for the factory.")
    ap.add_argument("--db", type=Path, help="SQLite database (default: the app's database)")
    ap.add_argument("--out", type=Path, default=OUT_DIR / "facts.json")
    args = ap.parse_args()
    conn = db.connect(args.db)
    if demo.seed(conn):
        print("Database was empty: filled it with the demo athlete.")
    out = numbered(analyse(conn, date.today()))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2))
    print(f"Wrote {len(out['facts'])} facts to {args.out} (as of {out['as_of']})")
    for fid, f in out["facts"].items():
        print(f"  {fid}  {f['name']} = {f['value']}")


if __name__ == "__main__":
    main()
