# Run record: prototype side hull, baseline and failure analysis (s-03e95497 step 1)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Code under test | prototype percept `336879b`, `teacher/hull.py` sha256 `9ff82b547cebce33b6dea61a120c7377959ca564e4fb4caf716723a35910e50c`, unmodified, read-only. No master or source lock is involved |
| Skill followed | chariot-skills `ad1d981` (orient, practice) |
| Host | the dev host, CPU only, cores 0-4. No GPU. The training host was only read |
| Tools | Python 3.10.12, numpy 1.26.4, OpenCV 4.11.0, SciPy 1.15.3, torch CPU (imported, not used by the labels mode) |
| Not blind to | the stored results, and the research note research/semantic-world.md (read before the final set) |

Kind: verified evidence, in simulation (CARLA recordings), with ground-truth labels. Nothing here was run on a board or
a real camera. The causes were found and the changes tried on the same recordings: these are diagnoses, not held-out scores.

## Headline facts

1. **The 0.133 is 2 of 15 objects** (95 % Wilson interval 0.04 to 0.38). It is too small a sample to call a rate.
2. **Zero beyond 8 m is by construction.** The chair depth table ends at 8 m and the code clamps the update range to it.
3. **The "labels" run is not a silhouette hull.** It uses ground-truth depth bins as well as ground-truth masks.
4. **Town05 is scored against the wrong objects.** The eval subtracts one median ego height; the route climbs from 0 to 10 m
   and 1.2 % of its frames lie within 0.3 m of that median. 15 objects are eligible that way, 36 with the local ground height.
5. With finer pixels, exact range, every frame and the timing correction together, the same voxel hull finds
   38/39, 95/103 and 23/26 of the visible objects (Town01, 02, 05).

## 1. Reproduction: PASS

`hull.py --pred labels --table chair --range 10 --frame-stride 2 --A 0.85 --B 0.3 --taus 0.5 --tau 0.5 --min-views 3`

| Town | Truth in route area | Eligible (0-8 m + 8-20 m) | Within 1 m, 0-8 m | Boxes | Against the stored JSON |
|---|---|---|---|---|---|
| 05 | 526 | 17 (15 + 2) | 2/15 | 6 | every score equal; box objects differ |
| 02 | 522 | 127 (126 + 1) | 61/126 | 97 | equal except yaw error (45.0 against 54.2 deg) |

In Town02 the differing box fields are yaw, a swap of hx and hy, and one covariance. The OpenCV version changes
the rectangle's angle convention; that this is the whole cause is inferred, not proved.

Town01 was the tuning town. At these settings its stored sweep gives 0.511 of 45. The 0.089 of 45 quoted in this
subject's plan note is a different setting (threshold 2.0, one view) and must not be compared with the rows above.

## 2. Method of the analysis

`diag.py` re-implements the fusion on the same inputs. At the prototype's settings it gives the same box counts and hits
(6, 97, 78 boxes; 2/15, 61/126, 23/45). Reference objects ("visible") are truth objects within 8 m, at local ground height,
with at least 10 labelled surface points; the target is the centre of those points, and parts within 0.5 m count once.
This gives 39, 103 and 26 objects, the same in every run. One box explains at most one object, nearest pair first.

The reference comes from the same ground-truth range that the hull fuses, so these recalls are optimistic. They compare
variants; they do not predict performance. Precision counts movers and unlisted objects as false.

## 3. Causes

| Cause | Evidence | Effect |
|---|---|---|
| Ground height in the eval | fact 4 | wrong eligible set in Town05; none in Town01 and Town02, which are flat |
| Truth box centre is not the visible part (lamp arms) | the visible centre is over 1 m from the box centre for 9/39, 21/103 and 1/26 objects | a correct box is scored as a miss, mainly in Town01 and Town02 |
| Images lag the recorded pose | along-track residual gives 0.053, 0.049 and 0.047 s (87, 356 and 59 looks); a 0.05 s shift brings it to 0.003, -0.001 and -0.003 s | 0.28 m at 5.7 m/s. One simulator tick; where in the recorder it arises was not traced |
| Coarse sampling (48 x 36) and depth bins against 0.2 m voxels | section 4. At 4-8 m a bin is 0.57 m, so a hit adds at most 0.85 x 0.20 / 0.57 = 0.30 | thin objects collect too little evidence |
| Few looks | median frames with labelled points per object: 11, 11 and 3; Town05 is driven at about 10 m/s | missed Town05 objects have a median of 2 confirming hits and a peak log-odds of 0.15 against a threshold of 0.5 |

Where the visible objects are lost at the baseline settings:

| Stage | Town01 | Town02 | Town05 |
|---|---|---|---|
| never confirmed | 0 | 0 | 1 |
| log-odds under the threshold | 0 | 15 | 17 |
| under 3 views | 0 | 1 | 2 |
| component under 4 voxels | 5 | 11 | 3 |
| merged, centre over 1 m away | 2 | 0 | 0 |
| found | 32 | 76 | 3 |

The stage search uses a small window about each object, so "found" can differ slightly from the matched recall below.

## 4. Ablations: one factor at a time against the rerun baseline

Hits within 1 m of the visible centre / visible objects; precision in brackets.

| Run | Town01 (39) | Town02 (103) | Town05 (26) |
|---|---|---|---|
| baseline | 32 (0.45) | 77 (0.84) | 6 (1.00) |
| pose shifted 0.05 s | 35 (0.50) | 75 (0.82) | 7 (1.00) |
| 96 x 72 labels | 30 (0.44) | 90 (0.84) | 15 (1.00) |
| exact range instead of bins | 30 (0.56) | 86 (0.76) | 9 (1.00) |
| every frame instead of every second | 32 (0.37) | 75 (0.82) | 10 (0.79) |
| no carving | 37 (0.46) | 90 (0.74) | 11 (1.00) |
| threshold 0.25 | 35 (0.36) | 81 (0.82) | 8 (0.91) |
| minimum 1 view | 32 (0.43) | 77 (0.83) | 9 (0.82) |
| shift + 96 x 72 + exact range + every frame | **38** (0.60) | **95** (0.85) | **23** (0.97) |

95 % Wilson intervals. Baseline: 0.67-0.91, 0.66-0.82, 0.11-0.42. Combined: 0.87-1.00, 0.85-0.96, 0.71-0.96.
No single factor explains the loss in all three towns. Most single-factor differences lie inside the intervals; the finer
labels in Town02 and Town05 are the clearest single gain. The timing shift alone does not clearly change recall at 1 m.

## 5. Masks without depth

| Run | Town01 | Town02 | Town05 |
|---|---|---|---|
| all masks pooled: hits, boxes, precision | 27/39, 286, 0.11 | 79/103, 206, 0.39 | 16/26, 419, 0.06 |
| oracle association, one object at a time: hits | 16/39 | 71/103 | 20/26 |
| of which: empty hull / centre over 1 m away | 12 / 11 | 26 / 6 | 5 / 1 |

Both use 96 x 72 labels, every frame and the shifted pose; a voxel must fall in the mask in 80 % of its views and in at least 3.
One setting was tried, not tuned. The oracle assigns a pixel to an object by its true 3D point and searches only within 6 m of the
object, so it is favourable to the method and has no precision figure. The two rows are therefore not a clean comparison.
Pooled masks give mostly ghosts. Association removes the merging but a hard 80 % rule often leaves an empty hull.

## 6. Coverage

Unseen azimuth per side, points 0.2 to 0.8 m above the ground, about base_link:

| Rig | 2 m | 4 m | 8 m |
|---|---|---|---|
| chair v3 geometry (chariot-device `b63f74e`), 100 deg network views | 16.0-23.0 deg | 16.5-19.5 deg | 17.0-18.0 deg |
| the same, 135 x 100.7 deg lens | 0 | 0 | 0 |
| the CARLA car rig, 137 deg, measured body mask | 178.5-77.5 deg | 36.0-0 deg | 0 |

- **The chair's network views leave a gap on each side**, at about 66 to 90 deg. A mask method there needs a side crop.
  This is computed from nominal geometry with an ideal lens. **NOT RUN**: the real ray tables, lens edge and occlusion by the chair and rider.
- The CARLA rig has no such horizontal gap, but the car body hides low points near it. Coverage was not isolated as a
  cause of the Town05 misses. The recordings are of a car, faster and with other cameras than the chair.

## 7. Inputs and outputs

Copied from the training host, `/storage/bigdata/opus/data/`: `cache/town{01,02,05}` without rgb, and from
`raw/record_2026_1116_{1029,1058,1339}` the CSV files and every 30th semantic and depth image. The sha256 of every cache array
and every vehicle_status.csv equals the source's. Read in place: `target/opus-taycann/out/truth_town{01,02,05}.json`.

| File under `/bigdata/chariot-ai-dev/dev/vector/` | sha256 |
|---|---|
| diag.py | `067d44281e3ec4a298c9d2beb520b3f904db0fbea8f204df909351cec53fab0e` |
| cover.py | `79cfacc1977b839a80c6b10a4bb5dd26208f2c8c524e696c8432b480f40ccb15` |
| out/SHA256SUMS (33 analysis results) | `ba0d86b1ee86ca810ac0781adb117989d1c0e4a498468332f416931d74c9c626` |
| out/base_town05.json | `5b0c70285bd2588fa20d189cdd32aca236c6cf84391124b678baaabba10eb98c` |
| out/base_town02.json | `efc10fa231c10626532c9d666e198aa44b3306de6e166764aa455d6d51d04249` |

Commands: `diag.py fuse TOWN NAME [k=v ...]` with `px=96`, `w=one`, `fs=1`, `dt=.05`, `carve=0`, `tau=0.25`, `mv=1`;
`px=96 w=mask fs=1 dt=.05 cls=0`; `w=assoc fs=1 dt=.05`; `diag.py pose TOWN DT`; `cover.py`. Logs are in `logs/`.
The scripts, inputs, results and logs are kept until the review of step 1. A full copy of the three records was made and deleted, as it was not needed.

## 8. Not covered

Teacher and student masks; IoU, extent, yaw and covariance calibration (the stored Town05 NEES rests on 2 matches);
pose noise; a tuned or soft silhouette fit; masks and depth at more than 96 x 72; the chair rig; anything beyond 8 m.
