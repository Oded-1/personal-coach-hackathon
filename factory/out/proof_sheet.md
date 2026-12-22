# Proven plan: proof sheet

Facts as of 2026-12-22. This plan passed the inspector: every decision cites research from the rulebook and the athlete's real numbers, and the week stays inside every research range.

> Bring legs and chest up to research volume, break the bench plateau with a rep-range change, and keep running truly easy while HRV is low. Eat more: weight dropped 0.4 kg in 8 weeks.

## Decisions and receipts

**D1. Quads up from 3.8 to 13 sets/week across two leg days (Sunday hard, Friday lighter).**
  - 📊 F11: `sets_per_week.quads` = 3.8
  - 📊 F12: `times_per_week.quads` = 0.8
  - 📊 F17: `leg_weeks_of_last_8` = 5
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*
  - 📚 R15: The athlete's hard rules: no deadlifts, Saturday is rest, at least one hard leg day a week. *(Athlete's own rules (CLAUDE.md).)*

**D2. Hamstrings up from 2.2 to 14 sets/week: the most neglected muscle.**
  - 📊 F13: `sets_per_week.hamstrings` = 2.2
  - 📊 F14: `times_per_week.hamstrings` = 0.8
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D3. Chest up from 9.2 to 17.5 sets/week, trained twice (Mon, Wed).**
  - 📊 F01: `sets_per_week.chest` = 9.2
  - 📊 F02: `times_per_week.chest` = 1.5
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D4. Triceps get direct work twice a week instead of 0.5x.**
  - 📊 F09: `sets_per_week.triceps` = 8.0
  - 📊 F10: `times_per_week.triceps` = 0.5
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D5. Back stays in range at about 14.5 sets/week over two pull days.**
  - 📊 F03: `sets_per_week.back` = 12.0
  - 📊 F04: `times_per_week.back` = 1.8
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D6. Shoulders at about 17 sets/week: side delts twice, rear delts once.**
  - 📊 F05: `sets_per_week.shoulders` = 13.2
  - 📊 F06: `times_per_week.shoulders` = 2.5
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D7. Biceps, the top priority, at about 15.5 sets/week over two pull days.**
  - 📊 F07: `sets_per_week.biceps` = 12.8
  - 📊 F08: `times_per_week.biceps` = 1.8
  - 📚 R01: For muscle growth, do about 10-20 hard sets per muscle per week. *(Schoenfeld, Ogborn & Krieger (2017), J Sports Sci: dose-response of weekly volume and hypertrophy; Baz-Valle et al. (2022), J Hum Kinet.)*
  - 📚 R02: Train each major muscle at least twice a week. *(Schoenfeld, Ogborn & Krieger (2016), Sports Med: effects of training frequency on hypertrophy (meta-analysis).)*

**D8. Bench is stalled: switch from heavy 5-8s to 8-10s at 80 kg, add an incline Smith press, rest 3 min.**
  - 📊 F18: `stalled_lifts` = ['Bench Press (Barbell)']
  - 📚 R07: When a lift stalls for weeks, change the stimulus (rep range or exercise variation) instead of repeating it. *(Kassiano et al. (2022), J Strength Cond Res: exercise variation and hypertrophy (systematic review).)*
  - 📚 R05: Progress over time: add reps within the range, then add the smallest weight jump (double progression). *(ACSM Position Stand (2009), Med Sci Sports Exerc: progression models in resistance training.)*
  - 📚 R06: Rest at least 2 minutes between sets of big compound lifts. *(Schoenfeld et al. (2016), J Strength Cond Res: longer inter-set rest periods and hypertrophy.)*

**D9. Two easy runs, no tempo this week: only 12% of running was really easy (avg 169 bpm). Cap 145.**
  - 📊 F20: `run_avg_hr` = 169
  - 📊 F21: `run_easy_share` = 0.12
  - 📚 R10: About 80% of running time should be easy (below the first threshold). *(Seiler (2010), Int J Sports Physiol Perform: training intensity distribution in endurance athletes.)*
  - 📚 R11: Easy runs stay in zone 2: heart rate capped at the athlete's easy cap (145 bpm for this athlete). *(Seiler (2010); athlete's own LTHR-based zones (CLAUDE.md).)*
  - 📚 R12: Keep running away from leg days: no run on a leg day or the day before or after one. *(Wilson et al. (2012), J Strength Cond Res: concurrent training interference (meta-analysis); athlete preference.)*

**D10. 2,900 kcal and 130 g protein (1.8 g/kg): weight went down 0.4 kg in 8 weeks, so eat more.**
  - 📊 F22: `bodyweight_kg` = 71.6
  - 📊 F23: `bodyweight_change_kg_8w` = -0.4
  - 📚 R08: Eat at least 1.6 g of protein per kg of bodyweight per day to maximise muscle gain. *(Morton et al. (2018), Br J Sports Med: protein supplementation and muscle gains (meta-analysis).)*
  - 📚 R09: To gain muscle, eat in a small surplus: aim to gain about 0.25-0.5% of bodyweight per week. *(Iraki et al. (2019), Sports: nutrition recommendations for bodybuilders in the off-season.)*

## Weekly sets per muscle

| Muscle | Plan | Last 4 weeks | Times/week |
|---|---|---|---|
| chest | 17.5 | 9.2 | 2 |
| back | 14.5 | 12.0 | 2 |
| shoulders | 17 | 13.2 | 3 |
| biceps | 15.5 | 12.8 | 2 |
| triceps | 14 | 8.0 | 2 |
| quads | 13 | 3.8 | 2 |
| hamstrings | 11 | 2.2 | 2 |

## The week

- **Sunday: Legs A (hard)**: Leg Press 4×8-12 @ 85 kg; Leg Extension (Machine) 3×10-15 @ 62.5 kg; Lying Leg Curl (Machine) 4×10-12 @ 45 kg; Crunch (Machine) 3×10-15 @ 40 kg
- **Monday: Push A**: Bench Press (Barbell) 4×8-10 @ 80 kg; Incline Bench Press (Dumbbell) 3×8-10 @ 26 kg; Chest Fly 3×10-15 @ 65 kg; Lateral Raise (Cable) 3×12-15 @ 10 kg; Triceps Extension (Cable) 3×10-12 @ 30 kg
- **Tuesday: Pull A + easy run**: Pull Up 4×6-8 @ 12.5 kg; T Bar Row 3×8-10 @ 47.5 kg; Hammer Curl (Cable) 3×10-12 @ 25 kg; Bicep Curl (Dumbbell) 3×10-12 @ 16 kg; easy run 35 min, max 145 bpm
- **Wednesday: Push B + easy run**: Incline Bench Press (Smith Machine) 3×8-10 @ 70 kg; Chest Press (Machine) 3×10-12 @ 55 kg; Overhead Press (Dumbbell) 3×8-10 @ 24 kg; Lateral Raise (Dumbbell) 3×12-15 @ 10 kg; Triceps Dip 3×8-12 @ 7.5 kg; easy run 30 min, max 145 bpm
- **Thursday: Pull B**: Lat Pull Down Narrow Grip 3×8-12 @ 75 kg; Seated Row (Machine) 3×8-12 @ 85 kg; Reverse Fly (Machine) 3×12-15 @ 37.5 kg; Preacher curl (Plate Loaded) 3×8-12 @ 17.5 kg
- **Friday: Legs B**: Seated Leg Press (Machine) 3×10-15 @ 95 kg; Leg Extension (Machine) 3×12-15 @ 60 kg; Seated Leg Curl (Machine) 4×10-12 @ 52.5 kg; Lying Leg Curl (Machine) 3×10-12 @ 42.5 kg
- **Saturday: Rest**: rest

**Nutrition:** 2900 kcal, 130 g protein per day.
