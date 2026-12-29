# Run record: side objects, level 0, clearance of the chair's outline (s-03e95497 step 2)

| | |
|---|---|
| Date | started 2026-12-29, finished 2026-12-30 |
| Run by | vector |
| Code under test | chariot-spatial `939d94ab155a18f0e84fc69648367857e3c03426`, `objects3d/side_objects.py` (reference, Python) |
| Test code | chariot-testing `2f4cbaef70ca561335917e032cbed0a43597198e`, `v1/objects3d`; judged by its `verdict.py` alone |
| Outline | front 0.95, rear 0.25, **half-width 0.40 m** (`safety_limits.json`, sha256 `5ea3020786c81e6110faf94cde57ec053f51bbedcf8d73cc116502edbb700af8`). The side limit has since become 0.45 m: **not tested here** |
| How | clean clones, pushed before the run; run once, 400 of 400 jobs. Ahead: seeds 500-799, worst case 500-999. Beside: 500-599. Development seeds from 1000 |
| Rig, host | v4; the dev host, CPU. Drawn scenes only: no recordings, no CARLA, no board |

Definitions and bars were frozen before the run. Two rules (the worst case, the choice of the contact) were changed after development scenes and before this run; old wording and reasons are in the
subject's `research/level0-definitions-run4.md`. All errors at half size: 0.5 deg and 1 cm per mount, pitch 0.5 deg, heading 0.5 deg per 5 m, 25 ms, roll 0.5 deg, common yaw 0.5 deg.
Worst case: all six, pitch +, heading and common yaw turning opposite ways. Bounds are one-sided 95 %.

## 1. Result

- **Clearance ahead: all new bars PASS**, with either contact.
- **Beside the path: FAIL.** The older radial bar (at most 5 % too far) is missed 2 s before the closest approach, with either contact.
- **Closer views: REJECTED** by the rule fixed before the run. The present ground contact stays.

## 2. Clearance ahead, worst case, 500 scenes

| | Bar | Present contact | Closer views |
|---|---|---|---|
| false clear over 0.10 m, at the stop | 2 % | 0 (bound 0.6 %) | 1, 0.2 % (0.95 %) |
| 1 s before | 2 % | 2, 0.4 % (1.3 %) | 4, 0.8 % (1.8 %) |
| 2 s before | 5 % | 11, 2.2 % (3.6 %) | 14, 2.8 % (4.3 %) |
| missing or too far in the way, 1 s before | 5 % | 0 (0.6 %) | 0 (0.6 %) |
| 2 s before | 5 % | 7, 1.4 % (2.6 %) | 9, 1.8 % (3.1 %) |

Halves, false clear at 2 s: heading + and yaw - 8 of 250 and 10 of 250 (present, closer); heading - and yaw + 3 and 4 of 250. In every other case (300 scenes each) at most 2.

**False clear over 0.30 m: four scenes, one cause.** Each time a post stands only 4 to 6 cm inside the edge of the outline. Its reported distance is right within a few centimetres, or too near,
but its place is off sideways by that much, so the way is reported free past it (1.5 to 3.6 m too much).

| Seed | Post inside the edge by | Seen with |
|---|---|---|
| 540 | 5.9 cm | worst case, both contacts, 1 s and 2 s; closer views also with mounts, common yaw -, all six with pitch -, 1 s |
| 591 | 4.3 cm | worst case: present 2 s; closer views 2 s, 1 s and **at the stop** |
| 602 | 6.1 cm | worst case: present 2 s; closer views 2 s and 1 s |
| 968 | 5.2 cm | worst case: closer views 2 s |

So the reported distance protects along the line of sight, **not sideways**. The outline needs a margin at its sides; how much was not tested.

## 3. Beside the path: the bar that failed

Boxes found and reported more than 0.10 m too far, 2 s before the closest approach, 100 scenes, bar 5 %:

| | Present contact | Closer views |
|---|---|---|
| worst case (budget all six; the same with the case's own) | 31 of 386, **8.0 %** (10.7 %) | 32 of 386, **8.3 %** (11.0 %) |
| pitch + alone, only that error stated | 21 of 391, **5.4 %** (7.6 %) | 21 of 391, **5.4 %** (7.6 %) |

At 1 s the highest is 4.5 %, after the pass 1.1 %. The third record passed this bar with the signs drawn at random; with the signs held at the bad side, as on a real chair, it does not hold.
No scene beside the path gave a false clear for the outline.
The noise-only bars pass: fit within 0.20 m 99 %, ellipse 93.8 % beside and 95.7 % ahead, no box 0, pairs 99.5 %.

## 4. Why closer views are rejected

Margin: a net of 1 % of the case's scenes, at each moment. Ahead it holds everywhere (largest net +3 of 500). Beside, objects missing or too far, it is exceeded twice, margin 1 scene:
worst case at the last moment 2 -> 4 (only new: 517, 527) and pitch + at 5 s into the pass 19 -> 22 (only new: 542, 563, 593). At other moments they are better by up to 3 scenes; the rule does not
offset one moment against another.

What the present contact costs: reported free way more than 0.20 m too short, of 300 scenes, at the stop / 1 s / 2 s before:

| | Present contact | Closer views |
|---|---|---|
| noise only | 103 / 201 / 243 | 0 / 0 / 25 |
| all six, pitch - | 201 / 299 / 300 | 3 / 15 / 234 |

With all six and pitch - the present contact is short by a median of 0.28 / 0.65 / 0.72 m, closer views by 0.02 / 0.11 / 0.27 m.

## 5. Limits

- The numbers hold only for a vertical calibration inside the budget: 0.5 deg = 1.4 px, shared by lens mapping, crop and mount. On development scenes 3 px on top of all six gave 20 of 100 false clears at 2 s.
- Known defect, not repaired: a stray box from a few early frames can stand in front of a real object (development seed 1078, 1.18 m short).
- Ideal shapes, flat ground, 1 m/s, no slip. Shares are development bars, not safety targets.
- The summary table of `level0.py report` stopped after the run on a number overflow in the bound for large counts. Repaired afterwards (this commit) and rebuilt from the saved results. `verdict.py`
  had finished before; with the repaired bound its output is byte for byte the same.

## 6. Files

| File | sha256 |
|---|---|
| verdict.json | `74cb42b80d3c608c49ef846214f072027c8ed805853452eee1da71d2a4fa0d29` |
| report_fixed.jsonl (52 cases) | `6ac3d95d2464ea9c9863fc7f21758b707cab9c6e00509d734e7d2ba59f78db0a` |
| OUT_SHA256SUMS (400 result files) | `a43ebea9ddc7f7bb5df8eaf20a500e2cc55c3e821a06833e93ea49fd4db2fac7` |
| report4.sh (the commands) | `e5ee3b017ffad0a424c3a8c7606dfabd44d8eb9b710c6d8f365b6202377a0d0e` |
| after4.py (causes, too-short table) | `69f70bf41452916c01ed1097b7468997cb06c34cacd0a416c1ec30a14e935609` |

Kept in vector's working directory on the dev host until the review.
