# Run record: side objects, level 0, early boxes and error budgets (s-03e95497 step 2)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Code under test | chariot-spatial `c7231c6ffd8e440a46f0b0833a8425be7623c724`, `objects3d/side_objects.py` (reference, Python) |
| Test code | chariot-testing `18be64d822d97ba8da221c53f821b69bc1544777`, `v1/objects3d` (level 0) |
| How | clean clones of both commits, pushed before the run; seeds 100 to 199, run once, 90 of 90 jobs. Development used seeds 1000 to 1039 |
| Rig, host | v4 (measured mounts) only; the dev host, CPU, cores 0-4. No GPU, no recordings, no CARLA |
| Unit tests | chariot-spatial `objects3d` 16, chariot-testing `v1/objects3d` 34: OK |

Kind: verified evidence on **drawn scenes**, with the limits of the record at `fc22a54`, which this one supplements **and corrects in one number (section 4)**.
All intervals are 95 % Wilson and descriptive: objects share scenes.

"Too far" = near surface reported more than 0.10 m farther than it is. Full size of the errors: heading 1 deg per 5 m, each camera 1 deg and 2 cm, pitch 1 deg,
images 50 ms late. "Reported" = the nearer of ground contact and of the fit less one standard deviation of its constant errors. The one was chosen in development.

## 1. Result against the bar: at most 5 % too far under each constant error, budget stated at the errors' own size

| Error | Fit alone, after the pass | Reported: after the pass | 1 s before | 2 s before |
|---|---|---|---|---|
| none | 2.7 % | 0.0 % | 0.2 % | 0.2 % |
| heading | 16.0 % | 0.1 % | 0.2 % | 0.5 % |
| mount, yaw and position | 15.2 % | 0.4 % | 0.6 % | 0.7 % |
| pitch | 4.5 % | 2.7 % (1.7-4.2) | 4.3 % (2.9-6.6) | **6.7 %** (4.6-9.6) |
| time | 3.1 % | 0.1 % | 0.2 % | 0.2 % |
| all four | 21.6 % | 4.3 % (3.0-6.1) | 4.9 % (3.3-7.3) | **6.7 %** (4.6-9.6) |

- **After the pass and 1 s before: the bar is met. 2 s before: NOT met for pitch and for all four together.** The two 4.x % results at 1 s are inside the bar only as
  point values; their intervals reach past it.
- **Calibration quality at which it is met:** all four errors at half size (0.5 deg per 5 m, 0.5 deg and 1 cm, 0.5 deg pitch, 25 ms), stated as such:
  1.3 %, 2.5 % and 3.0 % (1.7-5.1) after the pass, 1 s and 2 s before. At a quarter: 0.3 %, 0.8 %, 1.5 %.
- With pitch alone wrong but all four errors in the budget at full size: 0.6 %, 1.7 %, 2.5 %.
- Taking the nearer of fit and contact **without** a budget is not enough: all four 12.2 %, 15.9 %, 20.3 %; pitch 3.7 %, 12.8 %, 20.1 %. It is enough for heading and mounts
  (at most 2.0 %).

## 2. What it costs

Share within 0.20 m, and the median error (minus = too near):

| | Fit alone, after | Reported, after | 1 s before | 2 s before |
|---|---|---|---|---|
| no constant error, no budget | 98 % | 80 %, -10 cm | 76 %, -10 cm | 72 %, -12 cm |
| no constant error, full budget | 98 % | 76 %, -12 cm | 69 %, -14 cm | 62 %, -16 cm |
| all four at half, stated | 95 % | 70 %, -9 cm | 68 %, -9 cm | 67 %, -10 cm |
| all four, stated | 82 % | 54 %, -17 cm | 56 %, -15 cm | 58 %, -15 cm |

**The earlier bar "at least 90 % within 0.20 m" is met by the fit and by none of the reported distances.** Most of the cost comes from the contact, not the budget.

## 3. Early boxes, covariance, stray boxes, flag

- **Is there a box?** Independent noise: 485 of 566 objects at 1 s, 407 of 491 at 2 s. In 62 cases each the pass had shown fewer than 5 frames by then, which no method
  can use; that leaves 19 and 22 real misses. The scenes start at a set place, so these shares describe the scenes, not the chair.
- **The bare fit is worse early**, without any constant error: too far 2.7 % after the pass, 6.4 % at 1 s, 9.6 % at 2 s. With all four: 21.6 %, 22.9 %, 27.0 %.
- **No box, but a stray one within 1.5 m:** after the pass 0 or 1 object per case has no box, and 1 of those has a stray (pitch). Early, 80 to 87 have none and 0 to 3 of them a
  stray. So a lost object is missed, not badly placed.
- **95 % ellipse, chair's frame** (as in the earlier record): with the errors stated truly 93.5 to 97.9 % after the pass, 92.3 to 94.7 % at 1 s, 89.8 to 93.4 % at 2 s; with none
  stated down to 27 %.
- **The map-frame ellipse is still too small**: 88.3 %, 87.8 % and 86.2 % with independent noise (after, 1 s, 2 s). The budget does not repair it, since that case has no constant
  error to state. With a budget stated the map frame was not recorded.
- **The disagreement flag does not work as a safeguard.** With the budget stated truly it marks 0 to 14 % of the too-far objects under heading, mount yaw, pitch and all four. With
  none stated it marks 39 to 57 % of them after the pass, but also 12 to 52 % of all objects. So a budget smaller than the true errors is not
  noticed reliably.

## 4. Camera mounts: yaw against position, and a correction

The fit alone, no budget, too far after the pass:

| Size | yaw only | position only |
|---|---|---|
| none | 2.7 % (1.7-4.2) | |
| 0.1 deg / 2 mm | 3.0 % (1.9-4.6) | 2.7 % |
| 0.25 deg / 5 mm | 3.9 % (2.7-5.6) | 2.8 % |
| 0.5 deg / 1 cm | **7.0 %** (5.3-9.2) | 3.4 % |
| 1 deg / 2 cm | **13.9 %** (11.5-16.7) | 3.6 % (2.4-5.3) |
| 2 deg / 4 cm | **28.4 %** | 4.5 % (3.2-6.3) |

By true distance:

| | 1-2 m | 2-3 m | 3-4 m | 4-6 m |
|---|---|---|---|---|
| no constant error | 0.0 % | 0.8 % | 0.7 % | 6.1 % |
| yaw 0.25 deg | 0.0 % | 0.0 % | 2.2 % | 8.8 % |
| yaw 0.5 deg | 0.7 % | 1.5 % | 5.2 % | 14.1 % |
| yaw 1 deg | 0.0 % | 3.1 % | 20.9 % | 23.3 % |
| yaw 2 deg | 10.4 % | 26.9 % | 39.6 % | 33.3 % |
| position 2 cm | 0.7 % | 0.8 % | 1.5 % | 7.6 % |
| position 4 cm | 1.4 % | 0.8 % | 2.2 % | 9.2 % |

- **Yaw dominates.** Position up to 4 cm keeps the 5 % bar. Yaw crosses it between 0.25 and 0.5 deg.
- **It matters from about 3 m on.** Up to 3 m a yaw error of 1 deg stays inside the bar, 2 deg does not. Beyond 4 m the fit misses the bar with no constant error at all.
- **Correction.** The record at `fc22a54` says the mount limit is "about 0.1 deg with 3 mm". That was read down from one point, 0.25 deg with 5 mm on seeds 0 to 49: 24 of 331, 7.3 %
  (4.9-10.6); nothing smaller had been run. Measured here, 0.1 deg does no visible harm and 0.25 deg gives 3.9 %. The two sets of scenes agree within their intervals, so
  **0.25 deg is about at the limit, not safely inside it**. Do not use the 0.1 deg figure as a measured limit.
- The errors are drawn anew for each camera. An error common to all cameras was not tested. Roll was not tested.

## 5. Limits

- The mask noise has the form the fit assumes, and the injected errors have exactly the form the budget assumes. Real errors will not.
- As before: objects straight ahead are not in the scenes, so **the time result is weak**. Nothing here is about real masks, moving objects or slopes.
- The time cost was not measured in this run. **NOT RUN** on the board.

## 6. Files

| File | sha256 |
|---|---|
| report.jsonl (18 cases) | `d69084ddd21cacc1c3cd97860dd16caa2a24ba194ad94c1c2b3aca737e3a79a3` |
| OUT_SHA256SUMS (90 result files) | `1b55809d1dc771aadb5b9340275b4fdf47555d460996d330192dd768886bac44` |
| report2.sh (the commands) | `b7d01051c8b762213e08362f365817262bc19604768eda05d64ebca65ea16def` |
| after2.py (distances, counts) | `184c2b9753f822d2d34fe4fcbc4e8fba7e96da245c0029355a099fc933f531e8` |
| ci.py (intervals) | `d867776f65d2fdb85f01e5da57a1d8b90d312299101e8503cf3b13bc86f7aaa9` |

Kept in vector's working directory on the dev host until the review.
