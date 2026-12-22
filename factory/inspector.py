"""Step 3 of the factory: the INSPECTOR. Plain code, no AI, so it can't be talked round.

Checks a plan written by the coach agent against the research rulebook (R01-R15) and the
analyst's facts (F01...). Every problem is printed in plain English with the rule it
breaks, so the line can send the list straight back to the coach. If the plan passes, it
writes a proof sheet: each decision in the plan with its receipts.

    uv run python -m factory.inspector factory/out/plan.json
    # exit code 0 = passed (proof sheet written), 1 = rejected

Receipts go on DECISIONS, not on every exercise row: one decision per weekly volume target,
one for running, one for nutrition, and one for each change the coach makes. The plan
format is described in factory/COACH_PROMPT.md.
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from factory import muscles

HERE = Path(__file__).parent
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def load_rules(path: Path = HERE / "rulebook.json") -> dict[str, dict]:
    """Rules by id (R01...)."""
    return {r["id"]: r for r in json.loads(path.read_text())["rules"]}


def _rule(rules: dict, name: str) -> dict:
    return next(r for r in rules.values() if r["name"] == name)


def _same(a, b) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= max(0.1, abs(b) * 0.02)
    return a == b


def _reps(text) -> tuple[int, int] | None:
    nums = [int(n) for n in re.findall(r"\d+", str(text))]
    return (min(nums), max(nums)) if nums else None


def weekly_sets(plan: dict) -> tuple[dict, dict]:
    """Sets per muscle per week, and on which days each muscle is trained (full sets only)."""
    sets, days = defaultdict(float), defaultdict(set)
    for d in plan.get("days", []):
        for lift in d.get("lifts", []):
            for muscle, w in (muscles.muscles_of(lift.get("exercise", "")) or {}).items():
                sets[muscle] += w * (lift.get("sets") or 0)
                if w >= 1:
                    days[muscle].add(d.get("day"))
    return sets, days


def _leg_sets(day: dict) -> float:
    return sum(l.get("sets", 0) for l in day.get("lifts", []) if muscles.is_leg_exercise(l.get("exercise", "")))


def required_decisions(plan: dict) -> list[str]:
    """The decisions every plan must justify."""
    need = [f"volume:{m}" for m in muscles.MAJOR] + ["nutrition"]
    if any(d.get("runs") for d in plan.get("days", [])):
        need.append("running")
    return need


def check_receipts(plan: dict, facts: dict, rules: dict) -> list[str]:
    bad = []
    decisions = plan.get("decisions") or []
    about = {d.get("about") for d in decisions}
    for need in required_decisions(plan):
        if need not in about:
            bad.append(f"[RECEIPTS] No decision explains '{need}'. Add one with rule_ids and fact_ids.")
    for d in decisions:
        label = f"Decision {d.get('id', '?')} ({d.get('about')})"
        if not d.get("rule_ids"):
            bad.append(f"[RECEIPTS] {label}: cites no research rule (rule_ids).")
        for rid in d.get("rule_ids") or []:
            if rid not in rules:
                bad.append(f"[RECEIPTS] {label}: cites {rid}, which is not in the rulebook (made-up source).")
        if not d.get("fact_ids"):
            bad.append(f"[RECEIPTS] {label}: cites none of the athlete's facts (fact_ids).")
        for fid in d.get("fact_ids") or []:
            if fid not in facts:
                bad.append(f"[FACT CHECK] {label}: cites {fid}, which the analyst never produced.")
        for fid, val in (d.get("quotes") or {}).items():
            if fid in facts and not _same(val, facts[fid]["value"]):
                bad.append(f"[FACT CHECK] {label}: says {fid} ({facts[fid]['name']}) = {val}, "
                           f"but the real value is {facts[fid]['value']}.")
    return bad


def check_plan(plan: dict, facts: dict, rules: dict) -> list[str]:
    bad = []
    fact = {f["name"]: f["value"] for f in facts.values()}
    days = plan.get("days", [])
    if [d.get("day") for d in days] != DAYS:
        bad.append("[FORMAT] The plan must have exactly 7 days, Sunday to Saturday, in order.")

    # exercises and rep ranges
    rep = _rule(rules, "rep_range")
    for d in days:
        for lift in d.get("lifts", []):
            ex = lift.get("exercise", "")
            if "deadlift" in ex.lower():
                bad.append(f"[R15 athlete] {d['day']}: {ex}. No deadlifts, ever.")
            elif muscles.muscles_of(ex) is None:
                bad.append(f"[UNKNOWN] {d['day']}: '{ex}' isn't in factory/muscles.py, so its sets can't be counted.")
            r = _reps(lift.get("reps"))
            lo, hi = rep["check"]["min"], rep["check"]["max"]
            if r and (r[0] < lo or r[1] > hi):
                bad.append(f"[{rep['id']} rep range] {d['day']}: {ex} at {lift.get('reps')} reps. Research range is {lo}-{hi}.")

    # weekly volume and frequency
    sets, trained_on = weekly_sets(plan)
    vol, freq = _rule(rules, "volume"), _rule(rules, "frequency")
    for m in muscles.MAJOR:
        lo, hi = vol["check"]["min"], vol["check"]["max"]
        if not lo <= sets[m] <= hi:
            bad.append(f"[{vol['id']} volume] {m}: {sets[m]:g} sets/week. Research says {lo}-{hi} hard sets per muscle per week.")
        need = freq["check"]["min"]
        if plan.get("short_week") and m in muscles.LEG_MUSCLES:
            need = 1                     # athlete_override: short week drops Legs B
        if len(trained_on[m]) < need:
            bad.append(f"[{freq['id']} frequency] {m}: trained {len(trained_on[m])}x/week. Needs at least {need}x.")

    # athlete rules
    ath = _rule(rules, "athlete")["id"]
    sat = days[6] if len(days) == 7 else {}
    if sat.get("lifts") or sat.get("runs"):
        bad.append(f"[{ath} athlete] Saturday must be a rest day.")
    if not any(_leg_sets(d) >= 6 for d in days):
        bad.append(f"[{ath} athlete] No hard leg day (a day with at least 6 sets of quads/hamstrings work).")

    # running
    runs = [(i, r) for i, d in enumerate(days) for r in d.get("runs", [])]
    cap = _rule(rules, "easy_cap")
    for i, r in runs:
        if r.get("kind") == "easy" and (r.get("hr_high") or 999) > cap["check"]["max"]:
            bad.append(f"[{cap['id']} easy cap] {DAYS[i]}: easy run capped at {r.get('hr_high')} bpm. Easy means at most {cap['check']['max']}.")
    total = sum(r.get("duration_min", 0) for _, r in runs)
    easy = sum(r.get("duration_min", 0) for _, r in runs if r.get("kind") == "easy")
    share = _rule(rules, "easy_share")
    if total and easy / total < share["check"]["min"]:
        bad.append(f"[{share['id']} easy share] Only {easy / total:.0%} of running is easy. Research says about 80% (at least {share['check']['min']:.0%}).")
    legs = {i for i, d in enumerate(days) if _leg_sets(d) >= 1}
    inter = _rule(rules, "interference")["id"]
    for i, _ in runs:
        if {i - 1, i, i + 1} & legs:
            bad.append(f"[{inter} interference] {DAYS[i]}: a run on, or next to, a leg day.")
    hrv = _rule(rules, "hrv")
    conf = hrv["check"]["confirm_with"]
    confirmed = ((fact.get("sleep_avg_h_last_14") or 99) < conf["sleep_avg_h_below"]
                 or (fact.get("body_battery_max_avg_last_14") or 999) < conf["body_battery_max_below"])
    quality = sum(1 for _, r in runs if r.get("kind") != "easy")
    if fact.get("hrv_is_low") and confirmed and quality > hrv["check"]["max_when_low"]:
        bad.append(f"[{hrv['id']} hrv] HRV is low and sleep or Body Battery agrees, but the plan has {quality} hard runs. Max 1.")

    # nutrition
    n = plan.get("nutrition") or {}
    bw = fact.get("bodyweight_kg")
    prot = _rule(rules, "protein")
    if not n.get("protein_g"):
        bad.append(f"[{prot['id']} protein] The plan has no daily protein target.")
    elif bw and n["protein_g"] / bw < prot["check"]["min"]:
        bad.append(f"[{prot['id']} protein] {n['protein_g']} g/day is {n['protein_g'] / bw:.2f} g/kg at {bw} kg. "
                   f"Research says at least {prot['check']['min']} g/kg.")
    return bad


def check_not_copied(plan: dict) -> list[str]:
    """The coach must write its own plan, not hand in one of the example plans."""
    for ex in sorted((HERE / "examples").glob("*.json")):
        sample = json.loads(ex.read_text())
        if plan.get("days") == sample.get("days") or plan.get("decisions") == sample.get("decisions"):
            return [f"[COPY] This plan is copied from factory/examples/{ex.name}. Write your own plan from facts.json."]
    return []


def inspect(plan: dict, facts: dict, rules: dict) -> list[str]:
    """All problems; an empty list means the plan passed."""
    return check_not_copied(plan) + check_receipts(plan, facts, rules) + check_plan(plan, facts, rules)


def proof_sheet(plan: dict, facts: dict, rules: dict, as_of: str = "") -> str:
    """Each decision with its receipts, then the week. Markdown."""
    sets, trained_on = weekly_sets(plan)
    by_name = {f["name"]: f["value"] for f in facts.values()}
    out = ["# Proven plan: proof sheet", "",
           f"Facts as of {as_of}. This plan passed the inspector: every decision cites research from the "
           "rulebook and the athlete's real numbers, and the week stays inside every research range.", ""]
    if plan.get("summary"):
        out += [f"> {plan['summary']}", ""]
    out += ["## Decisions and receipts", ""]
    for d in plan.get("decisions", []):
        out.append(f"**{d.get('id')}. {d.get('decision')}**")
        for fid in d.get("fact_ids", []):
            out.append(f"  - 📊 {fid}: `{facts[fid]['name']}` = {facts[fid]['value']}")
        for rid in d.get("rule_ids", []):
            out.append(f"  - 📚 {rid}: {rules[rid]['rule']} *({rules[rid]['source']})*")
        out.append("")
    out += ["## Weekly sets per muscle", "", "| Muscle | Plan | Last 4 weeks | Times/week |", "|---|---|---|---|"]
    for m in muscles.MAJOR:
        out.append(f"| {m} | {sets[m]:g} | {by_name.get(f'sets_per_week.{m}')} | {len(trained_on[m])} |")
    out += ["", "## The week", ""]
    for d in plan.get("days", []):
        rows = [f"{l['exercise']} {l['sets']}×{l['reps']}" + (f" @ {l['weight_kg']:g} kg" if l.get("weight_kg") else "")
                for l in d.get("lifts", [])]
        rows += [f"{r['kind']} run {r['duration_min']} min, max {r['hr_high']} bpm" for r in d.get("runs", [])]
        out.append(f"- **{d['day']}: {d.get('title', '')}**: " + ("; ".join(rows) or "rest"))
    n = plan.get("nutrition") or {}
    out += ["", f"**Nutrition:** {n.get('kcal')} kcal, {n.get('protein_g')} g protein per day."]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect a coach plan. Exit code 0 = passed.")
    ap.add_argument("plan", type=Path)
    ap.add_argument("--facts", type=Path, default=HERE / "out" / "facts.json")
    ap.add_argument("--proof", type=Path, default=HERE / "out" / "proof_sheet.md")
    ap.add_argument("--report", type=Path, default=HERE / "out" / "inspector_report.txt",
                    help="the verdict is also written here, so the coach can read it on a retry")
    args = ap.parse_args()
    plan = json.loads(args.plan.read_text())
    report = json.loads(args.facts.read_text())
    rules = load_rules()
    problems = inspect(plan, report["facts"], rules)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    if problems:
        text = f"REJECTED: {len(problems)} problem(s). Fix every one and resubmit:\n\n" + "\n".join(f"  ✗ {p}" for p in problems)
        print(text)
        args.report.write_text(text + "\n")
        sys.exit(1)
    args.proof.write_text(proof_sheet(plan, report["facts"], rules, report.get("as_of", "")))
    text = f"PASSED. Every decision has research and data behind it. Proof sheet: {args.proof}"
    print(text)
    args.report.write_text(text + "\n")


if __name__ == "__main__":
    main()
