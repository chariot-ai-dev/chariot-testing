# Run record: side objects, level 0, objects ahead, roll and common yaw (s-03e95497 step 2)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Code under test | chariot-spatial `347669e9d1140e4cf9628fde0e658e15ac07423e`, `objects3d/side_objects.py` (reference, Python) |
| Test code | chariot-testing `0ad87831895bc63f4b753e86f62ce9fa81c6e54d`, `v1/objects3d` (level 0) |
| How | clean clones of both commits, pushed before the run; run once, 120 of 120 jobs. Beside the path: seeds 200 to 299. Ahead: seeds 200 to 499, one judged object each. Development used seeds from 1000 |
| Rig, host | v4 (measured mounts) only; the dev host, CPU, cores 0-4. No GPU, no recordings, no CARLA |
| Unit tests | chariot-spatial `objects3d` 17, chariot-testing `v1/objects3d` 40: OK |

Kind: verified evidence on **drawn scenes**. Third part of level 0, after the records at `fc22a54` and `c7231c6`; their limits hold here too. The definitions and bars were fixed on the
subject before any code of this part was run. Intervals are 95 % Wilson, descriptive.

Ahead: the chair drives 8 m at 1 m/s towards one object and stops 1.0 to 1.5 m before its near surface, measured from base_link. "1 s before" is about 2 to 2.5 m away, "2 s before" 3 to 3.5 m.
"Reported" is the distance meant for clearance: the nearer of ground contact and of the fit less one standard deviation of the stated constant errors.
Half size: 0.5 deg and 1 cm per mount, pitch 0.5 deg, heading 0.5 deg per 5 m, 25 ms, roll 0.5 deg per camera, 0.5 deg of yaw common to all cameras.

## 1. The bars: PASS

| Bar | Beside the path | Ahead |
|---|---|---|
| reported more than 0.10 m too far, at most 5 %; every error at half size, budget = the case's own errors | highest 1.5 % (0.7-3.2), roll, 2 s before | highest 1.0 % (0.3-2.9), all six, 2 s before |
| the same, budget = all six at half size | highest 1.3 % (0.6-2.7), all six, 1 s before | highest 1.0 % (0.3-2.9), all six, 2 s before |
| the fit within 0.20 m, at least 90 %; noise only | 99 % | 99 % |
| 95 % ellipse, chair's frame, 90 to 98 %; noise only | 92.3 % | 97.0 % |
| no box, at most 5 %; noise only, after the pass | 0 of 375 | 0 of 300 |

Beside the path only noise, roll, common yaw and all six were run here. The other single errors at half size were not run beside the path; at **full** size they are in the record at `c7231c6`.

## 2. Reported more than 0.10 m too far

Budget = the case's own errors. After the pass / 1 s before / 2 s before, in %:

| | Beside, reported | Beside, fit alone | Ahead, reported | Ahead, fit alone |
|---|---|---|---|---|
| noise only | 0.6 / 1.0 / 1.7 | 1.9 / 6.7 / 11.3 | 0 / 0 / 0 | 0 / 0 / 0.7 |
| roll, half | 0.9 / 0.6 / 1.5 | 3.0 / 7.3 / 9.1 | 0 / 0 / 0 | 0 / 0.7 / 3.0 |
| roll, full | 0.5 / 1.3 / 2.7 | 4.7 / 10.5 / 12.5 | 0 / 0 / 0 | 0 / 1.3 / 5.0 |
| common yaw, half | 0.8 / 0.8 / 1.0 | 2.5 / 9.6 / 12.3 | 0 / 0 / 0 | 0 / 0.3 / 0.7 |
| common yaw, full | 0.9 / 1.0 / 1.5 | 7.5 / 15.3 / 19.0 | 0 / 0 / 0 | 0.3 / 1.3 / 4.0 |
| heading, full | | | 0 / 0 / 0 | 0.3 / 1.7 / 4.7 |
| mounts, full | | | 0 / 0 / 0 | 0.7 / 5.3 / 13.3 |
| pitch, full | | | 0 / 0 / 1.3 | 1.0 / 3.0 / 7.7 |
| time, 50 ms | | | 0 / 0 / 0 | 1.7 / 4.0 / 6.0 |
| all six, half | 0.6 / 1.3 / 1.2 | 12.0 / 13.6 / 16.9 | 0 / 0 / 1.0 | 1.3 / 7.0 / 14.0 |
| all six, full | 1.2 / 3.1 / 3.4 | 22.4 / 20.9 / 26.7 | 0 / 0.7 / 4.7 | 12.3 / 26.7 / 35.3 |

- With 300 objects, 0 % means up to 1.3 % (the interval).
- **All six at full size, but only half stated: the bar breaks.** Beside 3.6 / 5.2 / 9.3 %, ahead 0 / 3.3 / 8.0 %. A calibration worse than the stated budget is unsafe, as before.
- **Time matters ahead, as expected.** The fit alone puts the object too far by the way driven: 1.7 % at 50 ms, 27.7 % at 100 ms, 99.3 % at 200 ms after the pass. The reported distance stays at 0 % up to
  100 ms, and at 200 ms when the 200 ms are stated. With 25 ms stated and 200 ms true it is 5.0 % after the pass. This is at 1 m/s; at another speed the error scales with it.

## 3. The largest error on the unsafe side (asked for by chariot, no bar)

Metres too far, the single worst object; after the pass / 1 s / 2 s before:

| | Beside, reported | Ahead, reported | Ahead, fit alone |
|---|---|---|---|
| noise only | 0.28 / 0.64 / 0.80 | none (-0.03 / -0.04 / -0.06) | 0.07 / 0.09 / 0.18 |
| all six, half | 0.25 / 0.27 / 0.41 | 0.03 / 0.07 / 0.18 | 0.59 / 0.16 / 0.30 |
| all six, full | 0.23 / 0.44 / 0.45 | 0.06 / 0.15 / 0.38 | 0.22 / 0.53 / 0.59 |

- **Ahead at half size the worst case after the pass is 3 cm.** An object at 1.0 m leaves 5 cm to the front limit of 0.95 m, so this fits; the worst 1 s before (7 cm) does not.
- **Beside the path single objects are far off even with noise only.** With noise only 4 of 4, 4 of 5 and 6 of 7 of the too-far objects (after, 1 s, 2 s) belong to a touching pair.
  The one nearer than 2 m (seed 295, box 6, truly 1.62 m away, reported 0.28 m too far) stands behind its partner, which hides its near side; the partner at 1.08 m is
  reported within 1 cm. In that scene the clearance is right. Only this scene was looked at one by one; the others were not.
- None of the worst boxes carries the mark `poor`, so the output does not show which they are.

## 4. Is there a box early? (asked for by chariot, no bar)

- **Ahead: 0 of 300 without a box, at 1 s and at 2 s before, in every case.** The chair sees the object from 8 m on here, without anything in front of it for long.
- Beside, noise only: 74 of 551 at 1 s and 82 of 488 at 2 s have none, including passes that had only just begun.

## 5. What it costs: the reported distance ahead is much too near

| | Within 0.20 m: reported | fit alone | Median error: reported |
|---|---|---|---|
| ahead, noise only, after / 1 s / 2 s | 44 / 37 / 22 % | 99 / 100 / 100 % | -21 / -23 / -27 cm |
| ahead, pitch at half size | 44 / 44 / 44 % | 99 / 100 / 100 % | -43 / -48 / -49 cm |
| ahead, all six at half size | 44 / 44 / 42 % | 99 / 100 / 97 % | -33 / -38 / -43 cm |
| beside, noise only | 80 / 75 / 71 % | 99 / 95 / 93 % | -9 / -10 / -11 cm |
| beside, all six at half size | 61 / 62 / 55 % | 95 / 90 / 87 % | -12 / -14 / -15 cm |

**The ground contact causes it, not the budget**: ahead the contact alone has the same medians. It takes the contact points of the whole approach, also those from 6 to 9 m, where one
pixel of the lower edge is several decimetres on the ground. The safety of the reported distance ahead rests on this large bias. Any repair of the contact has to pass these bars again.

## 6. Covariance

- With the errors stated truly the chair's-frame ellipse holds 92 to 95 % beside and 93 to 99 % ahead, after the pass.
- **Map frame: still too small** with noise only, 88.9 % beside and 82.3 % ahead. With heading drift alone it is meaningless (1 %): the budget describes the error as seen from the chair now, not
  from the start of the drive.

## 7. Limits

- Drawn, ideal objects on flat ground, masks right to about a pixel, whole objects in view from 8 m. No slope, no moving objects, no doorway.
- Only 1 m/s. The chair stops 1.0 m away; nothing nearer was tested.
- The injected errors have exactly the form the budget assumes. **NOT RUN** on the board.

## 8. Files

| File | sha256 |
|---|---|
| report.jsonl (24 cases) | `6b786adbdfc08a4f7e632002b4dc2571b73030e1b5720a600f3812cc30f7e3bf` |
| OUT_SHA256SUMS (120 result files) | `b7aa65c573a481b0fd0d7dcb5acd6dbc6cb6c93d94f6d806fd513b4b3158b8f2` |
| report3.sh (the commands) | `b1aa048478143cab35ce801244e6c9ab5d64d246ae830042b2f1f4a5d9ba9ff7` |
| after3.py (shares, intervals) | `09e70ece92e96659ef100e78732fa54e0609df081ce644da227497addb887ce2` |
| worst.py (largest errors, missing boxes) | `918cd320db85e057f77388d3d958b5138e2175484829feab7ee92a63615b3794` |

Kept in vector's working directory on the dev host until the review.
