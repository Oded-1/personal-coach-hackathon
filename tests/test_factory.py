"""The factory's analyst and inspector: good plans pass, every kind of slop is caught."""

import copy
import json
from datetime import date
from pathlib import Path

import pytest

from app import db, demo
from factory import analyst, inspector, muscles

EXAMPLES = Path(inspector.__file__).parent / "examples"
TODAY = date(2026, 12, 22)          # the example plans quote facts from this day's demo data


@pytest.fixture(scope="module")
def facts(tmp_path_factory):
    conn = db.connect(tmp_path_factory.mktemp("f") / "demo.db")
    demo.seed(conn, TODAY)
    return analyst.numbered(analyst.analyse(conn, TODAY))["facts"]


@pytest.fixture(scope="module")
def rules():
    return inspector.load_rules()


def plan(name="good_plan"):
    return json.loads((EXAMPLES / f"{name}.json").read_text())


def problems(p, facts, rules):
    return inspector.inspect(p, facts, rules)


def test_facts_have_ids(facts):
    assert facts["F01"] == {"name": "sets_per_week.chest", "value": 9.2}


def test_good_plan_passes_its_checks(facts, rules):
    p = plan()
    assert inspector.check_receipts(p, facts, rules) + inspector.check_plan(p, facts, rules) == []


def test_copying_an_example_plan_is_rejected(facts, rules):
    assert any("[COPY]" in x for x in problems(plan(), facts, rules))


def test_bad_plan_is_rejected_for_every_kind_of_slop(facts, rules):
    text = "\n".join(problems(plan("bad_plan"), facts, rules))
    for tag in ("No decision explains 'running'", "R99", "real value is 9.2", "Deadlift",
                "[R01 volume] chest", "Saturday must be a rest day", "[R10 easy share]", "[R08 protein]"):
        assert tag in text


def test_proof_sheet_lists_receipts(facts, rules):
    sheet = inspector.proof_sheet(plan(), facts, rules)
    assert "D8. Bench is stalled" in sheet and "📚 R07" in sheet and "📊 F18" in sheet


def test_short_week_lets_legs_train_once(facts, rules):
    p = plan()
    p["days"][5] = {"day": "Friday", "title": "Rest", "lifts": [], "runs": []}      # drop Legs B
    p["days"][0]["lifts"] += [{"exercise": "Leg Extension (Machine)", "sets": 4, "reps": "12-15"},
                              {"exercise": "Seated Leg Curl (Machine)", "sets": 6, "reps": "10-12"}]
    assert any("[R02 frequency] quads" in x for x in problems(p, facts, rules))
    p["short_week"] = True
    assert not any("frequency" in x for x in problems(p, facts, rules))


def test_low_hrv_alone_does_not_limit_hard_runs(facts, rules):
    p = plan()
    p["days"][2]["runs"] = [{"kind": "quality", "duration_min": 15, "hr_high": 185},
                            {"kind": "easy", "duration_min": 60, "hr_high": 145}]
    p["days"][3]["runs"] = [{"kind": "quality", "duration_min": 10, "hr_high": 185}]
    assert not any("[R13" in x for x in problems(p, facts, rules))        # HRV low, but sleep 7.5 h and BB fine
    short_sleep = copy.deepcopy(facts)
    fid = next(k for k, v in facts.items() if v["name"] == "sleep_avg_h_last_14")
    short_sleep[fid]["value"] = 6.2
    assert any("[R13" in x for x in problems(p, short_sleep, rules))


def test_every_rule_conflict_is_resolved(rules):
    for r in rules.values():
        if r.get("conflicts_with"):
            assert r.get("athlete_override"), f"{r['id']} conflicts with the athlete's rules but has no override"


def test_muscle_map_covers_the_plans_and_the_demo():
    names = {l["exercise"] for d in json.loads((Path("app") / "seed_plan.json").read_text())["days"] for l in d.get("lifts", [])}
    names |= {ex for day in demo.EXERCISES.values() for ex in day}
    assert [n for n in names if muscles.muscles_of(n) is None] == []
