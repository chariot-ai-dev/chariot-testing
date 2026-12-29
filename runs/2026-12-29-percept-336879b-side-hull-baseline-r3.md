# Run record r3: corrections to the percept 336879b side hull baseline after review

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Supersedes | `2026-12-29-percept-336879b-side-hull-baseline.md` (c791be9) and its `-r2` (7095665) **where a row below says so**. The original numbers stay readable there |
| Why | codex's review of s-03e95497 step 1 (changes requested). Every point was checked again on the data; none is disputed |
| Code | chariot-testing `a87c932` (`v1/objects3d`: `score`); percept `336879b`, read-only; scripts in section 8 |
| Host | the dev host, CPU only, cores 0-4. No CARLA, no new recordings |

Kind: verified evidence in simulation, with ground-truth labels. All comparisons are exploratory: they were made on the recordings the
causes were found on, and the variants share their targets. They establish no held-out performance.

## What changes

| Original claim | Now |
|---|---|
| reproduction 2/15 and 61/126 | **stands** |
| recall at 1 m against the visible reference | **stands**, as a diagnostic |
| every precision figure in sections 4 and 5 | **withdrawn**: a second box on one object counted as right. Section 1 |
| "zero beyond 8 m is by construction" | **withdrawn**. Section 2 |
| Town02 "equal except yaw error" | **incomplete**: covariance calibration differs too. Section 2 |
| Town05's low score comes from the wrong eligible set | **weakened**: the ground error is real, but does not alone explain low recall. Section 3 |
| causes stated as causes | **now hypotheses**, except the ground error. Section 4 |
| the pixel convention was not mentioned | the prototype and diag.py are off by almost half a coarse cell. Section 5 |
| images lag by one simulator tick | the estimate stands; the mechanism is a **hypothesis**. Section 6 |
| "pooled masks give mostly ghosts" | they leave many **unmatched boxes**; these may be ghosts, duplicates, movers or unlisted objects |
| r2: 1, 8 and 3 are "failures of the hull" | the bookkeeping stands; it does not prove one physical cause per object |

## 1. Precision from the same pairs as recall

Matched pairs / all boxes. The saved boxes are unchanged. Regression test: two boxes on one target give precision 0.5
(`test_a_duplicate_box_costs_precision`; 18 tests, OK).

| Run | Town01 | Town02 | Town05 | Gained/lost objects against the baseline (01, 02, 05) |
|---|---|---|---|---|
| baseline | 32/78 (0.410) | 77/97 (0.794) | 6/6 (1.000) | |
| pose shifted 0.05 s | 35/80 (0.438) | 75/96 (0.781) | 7/8 (0.875) | 5/2, 3/5, 3/2 |
| 96 x 72 labels | 30/72 (0.417) | 90/115 (0.783) | 15/19 (0.789) | 3/5, 19/6, 9/0 |
| exact range | 30/64 (0.469) | 86/125 (0.688) | 9/10 (0.900) | 4/6, 13/4, 3/0 |
| every frame | 32/99 (0.323) | 75/93 (0.806) | 10/14 (0.714) | 3/3, 4/6, 5/1 |
| no carving | 37/97 (0.381) | 90/129 (0.698) | 11/11 (1.000) | 5/0, 20/7, 5/0 |
| threshold 0.25 | 35/110 (0.318) | 81/108 (0.750) | 8/11 (0.727) | 4/1, 5/1, 3/1 |
| minimum 1 view | 32/81 (0.395) | 77/99 (0.778) | 9/11 (0.818) | 0/0, 0/0, 4/1 |
| combined | 38/83 (0.458) | 95/128 (0.742) | 23/29 (0.793) | 7/1, 20/2, 17/0 |
| pooled masks | 27/286 (0.094) | 79/206 (0.383) | 16/419 (0.038) | not compared |

The combined run raises recall in all three towns, but precision **falls** in Town02 and Town05. The Wilson intervals of the original are
descriptive only: objects share a drive. Runs are compared by the paired gains and losses, not by whether intervals overlap.

## 2. Range and reproduction

- Voxel updates are limited by distance to a **camera**; the score bands use the closest horizontal distance from the **ego path** to the
  truth centre, with 1 m of tolerance. The table limits the useful range but does not force zero.
- 8-20 m band at 1 m: **Town02 1/1** (stored and rerun), Town05 0/2. The 20-40 m band has no truth objects: it is unavailable, not 0.
- Town02 covariance calibration, rerun against stored: NEES (3 dof) mean 26.186 against 39.808, median 6.925 against 9.242, 95 % coverage
  0.548 against 0.468. The position-only NEES agrees (7.339, 0.742). OpenCV's angle convention stays a tentative explanation.

## 3. The reference, defined

- **Points**: every second frame, 96 x 72, pose shifted 0.05 s, true range under 8 m, obstacle and vehicle classes together.
  **Target**: the middle of the 5-95 % span in x and y of at least 10 points in the truth box padded by 0.3 m (0.2 m in height). The first centre within
  0.5 m is kept. The reference shares the hull's range, so it favours the hull.
- Median frames per object are 11, 11 and 3 in those every-second frames; over all frames 22, 22 and 6.
- **Labels depended on the truth's order.** Reversing it keeps 39, 103 and 26 targets but turns 52 Town02 "poles" into 32. With all labels kept:

| Town | pole only | pole + sign | pole + light | light only | static | dynamic | static + dynamic |
|---|---|---|---|---|---|---|---|
| 01 | 9 | 1 | 4 | 0 | 24 | 0 | 1 |
| 02 | 32 | 16 | 4 | 1 | 47 | 3 | 0 |
| 05 | 24 | 2 | 0 | 0 | 0 | 0 | 0 |

  All 9, 21 and 1 large centre offsets are on objects with a pole label. This table replaces r2 section 1.
- **Town05 eligibility**: only 9 objects are in both the median-height 15 and the local 36. The same six boxes score 2/15, 4/36 and 6/26 (visible parts).
  A corrected set is another population, not an explanation of the recall.
- diag.py differs from the prototype's scoring: it has no "at least three projections" rule, and it pairs nearest first in one band; the
  prototype pairs by box score across bands. The counts agree at the baseline settings.

## 4. Causes, reworded

| Finding | Status |
|---|---|
| one median ground height in the eval | **established** as an error of the Town05 score |
| the truth box centre is not the visible part, for poles with arms | established for 31 objects; its share of the misses is not isolated |
| coarse labels | plausible. More pixels also change the registration |
| depth bins | the bound of 0.30 per hit holds. "Exact range" also changes hit weight, tolerance and carving, so quantization is not isolated |
| few looks in Town05 | plausible: sparse evidence. Speed and coverage were not varied on their own |

Local-window failures are not the same as unmatched objects. Town05 has 23 window failures, 3 of them matched. The 20 unmatched objects have a median
window maximum of **1 confirmation and 0.03 log-odds**; the 2 and 0.15 of the original belong to the 23.

**Oracle association** is privileged: a pixel may count for several padded boxes, the search is centred on the reference, views without assigned pixels are
left out of the denominator, and the largest component is taken. "Empty hull" includes components under 4 voxels. One hard rule was tried. This motivates
testing alternatives; it shows neither the effect of association alone nor that a soft rule is better.

## 5. The pixel convention

The cached labels and ranges are source pixels taken at rows and columns 0, 8, 16, ...: **136,633 of 136,633** finite ranges under 8 m equal the raw
image at offset 0 (40 images per town; at offset 1 under 8 %). Their centre is index + 0.0625 at 96 px and + 0.031 at 48 px. The prototype and
diag.py treat a sample as its whole cell, centred at + 0.5.

| Run | Town01 | Town02 | Town05 |
|---|---|---|---|
| baseline, original reference | 32/78 | 77/97 | 6/6 |
| the same boxes, corrected reference | 32/78 | 76/97 | 4/6 |
| **baseline fused again with aligned pixels** | 29/83 | 79/94 | 9/10 |
| 96 x 72 labels, aligned | 25/80 | 89/109 | 15/21 |
| combined, corrected reference | 38/83 | 95/128 | 23/29 |
| **combined, fused again with aligned pixels** | **31/99** | 92/120 | 24/35 |

(hits / boxes; targets 39, 103, 26. Every row but the first uses the corrected reference.)

- **Aligned pixels have a mixed effect on this score**: the Town05 baseline goes from 4 to 9 hits, the Town01 combined run from 38 to 31.
  In the combined run, for objects found both ways, the median centre distance goes from 0.084 to 0.056 m
  in Town02 and from 0.116 to 0.062 m in Town05 (Town01 0.09 to 0.10 m).
- **Town01 loses 8 objects and gains 1.** In all 8 a long aligned box (5.8 to 18 m) reaches the object: neighbours have grown together, so the centre is wrong.
  The longest box grows from 6.2 to 26.6 m. That the old offset kept them apart by accident is the likely reading, not a test.
- For step 2: align the rays, and **separate touching objects**; connected voxels alone do not do it. The combined 38/39 must not be used as a target for Town01.

## 6. Timing: an estimate and a hypothesis

| Estimate of the lag (s) | Town01 | Town02 | Town05 |
|---|---|---|---|
| all looks, original | 0.053 | 0.049 | 0.047 |
| median per object first (11, 66, 14 objects) | 0.053 | 0.049 | 0.050 |
| all looks, corrected pixels | 0.052 | 0.050 | 0.047 |

About 0.05 s for the physics-driven recordings, robust enough to test a correction in their reader. The near-zero residual after subtracting 0.05 s uses the
same looks: it is no independent confirmation. That the simulator causes it is a **hypothesis**; the controlled check is **NOT RUN**. No universal correction.

## 7. Coverage

Corrected in `2026-12-29-objects3d-dae90e9-step2-preparation-r2.md`.

## 8. Files under `/bigdata/chariot-ai-dev/dev/vector/`

diag2.py is diag.py with options for the pixel centre and one-to-one precision; with the options off it reproduces the original Town05 baseline boxes exactly.

| File | sha256 |
|---|---|
| diag2.py | `241791d7da153cbc4160846e39ab6aa9a901c58741d9f64c66f7fe37cd53848c` |
| rescore.py | `dc5b8cce21ba16f895ec832d47b3db7c43173158f8338261628730e29fd10981` |
| losses.py | `c03d8d3bec565f0a647587893326d224242efa9aa3886313a28b95256c1c00bd` |
| pxconv.py | `5d15ac83fa1d3c1dd5d6f9c25915cb5fbafd116ace0fd9d4a5093872f33f7a15` |
| logs/rescore.log | `553ed3ef7611af73a745aa0914cb1755dde69a45dd9394383606ab61e3dfc55e` |
| logs/losses.log | `abaa2e0c6dc404cdf9c9d405042a42b6e0eaedeb2b50215bce90802a55ae1210` |
| out/R3_SHA256SUMS | `618f700b53eb7ab485e29a91185bbc231eb225a88ec82d1bc22c33603da8b6b5` |
