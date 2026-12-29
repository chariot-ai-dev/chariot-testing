# Run record r2: addition to percept 336879b side hull baseline (what the visible objects are; the recall gap)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Supersedes | `2026-12-29-percept-336879b-side-hull-baseline.md` (chariot-testing c791be9): **adds two tables**. No row is withdrawn |
| Why | the subject owner's acceptance note on s-03e95497 step 1 |
| Code, inputs, host | unchanged. New script `/bigdata/chariot-ai-dev/dev/vector/gap.py`, sha256 `b2694f8ee3e2224d89fca63a97be5a5579c3c04a2530613ffa6f7b57bcebd155`; outputs `logs/gap_01.log` `8d240ad221a623c8d034a5bd407f0d563991fd85ee44c07549fc8100f005a1bb`, `logs/gap_02.log` `1790e58e4e49f630c7d9fe47a9d8db70ea21b33302926b3760bc777df17ace63`, `logs/gap_05.log` `6a80cc93b0cf79f484dc84a1485e0e76de4ffcc918faf4828e13a54c9c2d89e9` |

Kind: verified evidence, in simulation, with ground-truth labels, on the dev host's CPU.

## 1. What the visible objects are

| Town | Visible | Poles | Static props | Dynamic props | Traffic lights | Vehicles, people |
|---|---|---|---|---|---|---|
| 01 | 39 | 14 | 25 | 0 | 0 | 0 |
| 02 | 103 | 52 | 47 | 3 | 1 | 0 |
| 05 | 26 | 26 | 0 | 0 | 0 | 0 |

**The record says nothing about vehicles or people**, and extent and yaw are barely tested: the median visible extent in
Town05 is 0.26 m, about one voxel.

## 2. The combined run against the whole truth list

Every truth object within 8 m that reaches into the grid at local ground height, matched at 1 m to its box centre.

| | Town01 | Town02 | Town05 |
|---|---|---|---|
| truth objects | 45 | 126 | 36 |
| **matched** | **30** | **79** | **23** |
| visible part found, but no box within 1 m of the truth box's centre (off-centre boxes, mostly lamps) | 9 | 21 | 1 |
| visible part found, but that box was matched to a neighbouring truth object | 4 | 16 | 2 |
| visible object the hull missed | 1 | 8 | 3 |
| a second truth box of an object already counted | 1 | 0 | 4 |
| 1 to 9 labelled points | 0 | 0 | 2 |
| no labelled point | 0 | 2 | 1 |

Each column adds up to its truth count. Of the 15, 47 and 13 unmatched objects, 1, 8 and 3 are failures of the hull; the rest
come from how the truth list is built and matched. One box may match only one truth object, so a second truth box on the same
post can be matched in place of the counted one; that is the "neighbouring" row.
