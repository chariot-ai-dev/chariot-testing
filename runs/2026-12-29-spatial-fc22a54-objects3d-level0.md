# Run record: side objects from masks and odometry, level 0 (s-03e95497 step 2)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Code under test | chariot-spatial `fc22a5457d664705d8233ed0dc482496118f97a5`, `objects3d/side_objects.py` (reference, Python) |
| Test code | chariot-testing `aade199f3df861623793444f83d1d076cfb6c448`, `v1/objects3d` (level 0) |
| How | clean clones of both commits, pushed before the run; seeds 0 to 99, run once. Development used seeds 1000 to 1039 |
| Host | the dev host, CPU, cores 0-4. No GPU, no recordings, no CARLA |
| Tools | Python 3.10.12, numpy 1.26.4; OpenCV and SciPy for the hull baseline only |
| Unit tests | chariot-spatial `objects3d` 12, chariot-testing `v1/objects3d` 30: OK |

Kind: verified evidence on **drawn scenes**: ideal posts and boxes, flat ground, a mask for every object that is right to about a pixel, the chair passing at 1 m/s
with at least 1 m to every object. It tests the geometry. It says nothing about real masks, real shapes, kerbs or people.

The bars and the definitions were fixed on the subject before the first run. One was made more exact during development: the ellipse is judged in the chair's frame
with the stated noise of one pose added, and in the map's frame without it (`map`). Both are given.

## 1. The bars, independent noise: PASS on both rigs

Masks about 1 px, poses 2 cm and 0.5 deg, new in every frame. 672 objects in 100 scenes, 669 with at least 20 deg change of bearing. 95 % Wilson intervals are
descriptive: objects share scenes.

| Measure | Bar | v4 (measured mounts) | v3 (nominal) |
|---|---|---|---|
| near surface reported more than 0.10 m too far | at most 5 % | **2.4 %** (16/666; 1.5-3.9) | **2.7 %** (18/664) |
| near surface within 0.20 m | at least 90 % | **98.0 %** (653/666) | **98.9 %** |
| touching pairs as two, or covered by one | at least 95 % | **98 %** (98 as two; interval 93-99) | **96 %** (90-98) |
| truth in the 95 % ellipse, chair's frame | 90 to 98 % | **92.8 %** (map: 87.5 %) | **94.4 %** (map: 88.3 %) |
| no box, though seen over 1 s within 4 m | at most 5 % | **0.2 %** (1/404) | **0.2 %** (1/405) |
| centre error, median | no bar | 3.7 cm | 3.6 cm |
| boxes that match nothing | no bar | 11 | 9 |

- The pair bar is met, but 100 pairs cannot show that the true rate is above 95 %.
- **The map-frame ellipse is somewhat too small** (87.5 %): the box's own covariance is optimistic; the pose noise added in the chair's frame hides it.
- The two rigs do not differ in a way that matters: the median near-surface error is 1.8 cm (v3) and 2.0 cm (v4). The lower front cameras cost nothing here.
- Identity swaps: 260 in 36,893 masks; 182 masks sat in another object's track; 2,221 masks were given to none. In one pair (seed 1) a post was missed.

## 2. Against the two baselines, v4, independent noise

| | Too far | Within 0.20 m | Pairs | No box | Passes |
|---|---|---|---|---|---|
| **the fit** | 2.4 % | **98.0 %** | 98 % | 0.2 % | all |
| ground contact alone | 2.0 % | 81.1 % | 98 % | 0.2 % | all but within 0.20 m; states no covariance |
| aligned voxel hull, 0.2 m, masks pooled | 1.1 % | 30.2 % | 92 % (1 % as two) | 17.8 % | only the first |

Ground contact uses the fit's own tracks, which favours it. The hull reports objects 0.34 m too near (median).

## 3. Constant errors, each on top of the independent noise (v4)

| Error, full size | Too far: fit | contact | Within 0.20 m: fit | contact | Ellipse, fit |
|---|---|---|---|---|---|
| none | 2.4 % | 2.0 % | 98 % | 81 % | 93 % |
| heading drift 0.5 deg per 5 m | **7.8 %** | 2.0 % | 98 % | 81 % | 80 % |
| heading drift 1 deg per 5 m | **21.6 %** | 2.0 % | 95 % | 79 % | 45 % |
| each camera 1 deg and 2 cm off | **19.5 %** | 1.8 % | 89 % | 80 % | 35 % |
| pitch 1 deg | 3.2 % | **28.2 %** | 98 % | 47 % | 92 % |
| images 50 ms older than their pose | 2.9 % | 2.0 % | 98 % | 81 % | 76 % |
| all four at 1 deg, 2 cm, 50 ms | **23.1 %** | **25.1 %** | 85 % | 46 % | 25 % |

Size at which the fit breaks the 5 % bar (scaled x 0.25 to x 4, seeds 0 to 49; there 2.7 % without any constant error). Read between two sizes, so approximate:

| Error | Breaks at about | Measured points |
|---|---|---|
| heading drift | **0.25 deg per 5 m** | 0.25: 5.1 %, 0.5: 9.1 % |
| camera mount | **0.1 deg with 3 mm** (yaw and position scaled together, not separated) | 0.25 deg, 5 mm: 7.3 % |
| pitch | 2 deg | 1: 3.2 % (all seeds), 2: 5.1 % |
| time | not up to 200 ms | 200 ms: 3.9 % |
| all together | below a quarter of the full sizes | a quarter: 8.2 % |

**The damage is at a distance.** Share too far, fit, by true distance:

| | 1-2 m | 2-3 m | 3-4 m | 4-6 m |
|---|---|---|---|---|
| independent noise | 0.7 % | 1.5 % | 2.4 % | 3.9 % |
| heading 1 deg per 5 m | 0.7 % | 4.5 % | 20.6 % | 43.5 % |
| mount 1 deg, 2 cm | 0.7 % | 13.4 % | 27.0 % | 30.1 % |
| all four | 4.0 % | 17.2 % | 31.7 % | 33.2 % |

- **The stated covariance does not hold constant errors**, as designed. With any of them it is too small, so a consumer must not trust it until the chair is calibrated.
- **The time result is weaker than it looks.** The near surface is judged at the closest approach, where a late image moves an object along the path and hardly
  changes its distance. For an object straight ahead 50 ms is 5 cm at 1 m/s. The ellipse shows it: 76 %.
- **Why contact stands heading and mount errors**: it reports 9 cm too near in the median. An exploratory look after the run, not a planned test: the fit's
  distances shortened by 9 cm give 5.3 % (heading), 8.2 % (mount) and 1.2 % (pitch) too far. So the margin explains most, not all, of it.

## 4. Imperfect masks (v4)

| | Too far | Within 0.20 m | Pairs | Ellipse |
|---|---|---|---|---|
| 20 % of the masks missing | 3.3 % | 97 % | 97 % | 94 % |
| the pair as one mask in 30 % of the frames | 2.7 % | 95 % | 98 % | 94 % |
| the pair always as one mask | 2.3 % | **89 %** | **94 %** (20 % as two) | 93 % |
| all constant errors, 20 % missing, 30 % merged | **21.9 %** | **79 %** | 99 % | 35 % |

A mask that always holds two unlike things is not one box. The fit's residual shows it (`poor`), and the box is then widened to the ground contacts.

## 5. Time

About 6 ms per object and frame in Python on one core of the busy dev host, tracking and final fit together (10 scenes). In the parallel run it was 6 to 26 ms
because of the load. **NOT RUN** on the board.

## 6. Limits

- Nothing here measures how early a box becomes good: the final box after the pass is judged.
- Mask noise in the scenes has the form the fit assumes (shift and growth). Real masks will not.
- Objects straight ahead, closer than 1 m, moving, hanging or on a slope are not in the scenes.

## 7. Files

| File | sha256 |
|---|---|
| report.jsonl (37 cases) | `da7d4fdc2514a39d1e63c9af8e17a7311aa2c7f4db783dd6b9448a23bc4b61fb` |
| OUT_SHA256SUMS (125 result files) | `1a0068df713b93b04f2a13a9e20b94df28c0154f2614f5f3daa7df5707a596fc` |
| report.sh (the commands) | `6a52e26573fbacb72ff81044b12876b310143f5bd45566a2fccc5477ca6a96e6` |
| after.py (intervals, distances, the exploratory look) | `c93f55439fe2fb0bfdae3d0bb4a15f243667695a5bf5e493984e4b86edcd1a32` |

Kept in vector's working directory on the dev host until the review. Everything can be drawn again from the two commits.
