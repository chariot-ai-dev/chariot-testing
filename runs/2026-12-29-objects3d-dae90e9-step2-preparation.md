# Run record: preparation for step 2 of s-03e95497 (timing, truth, coverage)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Code | chariot-testing `dae90e9` (`v1/objects3d`); prototype percept `336879b` and its recorder, read-only |
| Host | the dev host, CPU only, cores 0-4. The training host was only read |
| Data | 15 chair recordings, `chair_v3` without rgb, copied from the training host `/storage/bigdata/chariot/datasets/visual/carla-chair/chair_v3`; 6930 files, every sha256 equal to the source. List: `data/chair_v3.SHA256SUMS` `70a06a28463005b031d6c5c8300ee1d0cfd6bde755b1a16f144df31442a9ec4c` |

Kind: verified evidence in simulation, and geometry computed from nominal values. Held-out recordings were read for counts,
timing and people only; no reconstruction was run on them.

## 1. Where the 0.05 s lag arises: in the simulator, for the physics-driven car

| Stage | Check | Result |
|---|---|---|
| Recorder | read in source | it saves only the image whose frame number equals the tick, and reads the pose after that tick. Rows are two ticks (0.10 s) apart, so a row error would show 0.10 s, not 0.05 s |
| Reader and cache | raw range against cached range at row offsets -1, 0, +1 | 0 fits in all three towns: 0.001 m, against 0.003 to 0.030 m at the neighbouring rows |
| Chair recordings, where the rig is teleported before the tick | along-track residual abeam | medians -0.006 to 0.065 m in the 8 recordings with looks (4 to 197 looks each). A one-tick lag would show 0.75 m |

What remains is the simulator: the image of a tick shows a physics-driven car at the previous tick's pose. This is by elimination;
a controlled CARLA run was **NOT RUN**. **The fix belongs in the reader of physics-driven recordings** (use the pose one tick
earlier). It must not be a constant in the fusion: the chair recordings do not need it. The real chair has its own exposure delay,
which nothing here measures.

## 2. Truth module: PASS

`python3 -m unittest discover -s v1/objects3d`: 15 tests, OK. Static targets within 8 m on the chair recordings:

| Recording | Side of the split | Eligible | Visible targets | Frames with people / vehicles within 8 m |
|---|---|---|---|---|
| town01_v3_p1 | tune | 36 | 33 | 163 / 3 of 250 |
| town01_v3_p2 | tune | 38 | 25 | 178 / 100 of 250 |
| town01_v3_p3 | tune | 50 | 25 | 165 / 34 of 250 |
| town03_v3_p1 | tune | no truth | no truth | 107 / 7 of 250 |
| town03_v3_p2 | tune | no truth | no truth | 157 / 0 of 250 |
| town03_v3_p3 | tune | no truth | no truth | 140 / 2 of 250 |
| town10hd_v3_p1 | tune | no truth | no truth | 183 / 92 of 250 |
| town10hd_v3_p2 | tune | no truth | no truth | 183 / 93 of 250 |
| town10hd_v3_p3 | tune | no truth | no truth | 220 / 0 of 250 |
| town02_v3_nom | held out | 13 | 12 | 144 / 0 of 150 |
| town02_v3_lo | held out | 33 | 28 | 124 / 0 of 150 |
| town02_v3_hi | held out | 22 | 20 | 148 / 0 of 150 |
| town05_v3_p1 | held out | 14 | 8 | 171 / 7 of 250 |
| town05_v3_p2 | held out | 6 | 3 | 225 / 0 of 250 |
| town05_v3_p3 | held out | 2 | 1 | 167 / 0 of 250 |

- **The held-out set is thin**: 60 targets in Town02 (three passes, so an object may repeat) and 12 in Town05.
- **Parked vehicles are almost absent**: one, in town01_v3_p2, in the three towns with truth. The other vehicle points there are traffic.
  In Town03 and Town10HD parked cars cannot be told from traffic without truth boxes. The car recordings have none within 8 m.
- **People are common** in every chair recording, but the chair recordings carry no boxes for them, only class pixels.
  In the car recordings, sampled truth has 3 walkers within 8 m in Town01, 1 in Town02 and 0 in Town05.
- A people or vehicle score needs new recordings with actor boxes, and static truth for Town03 and Town10HD. Both need CARLA runs.

## 3. Coverage of the sides

Lens: the KB4 fit in the prototype's rig file (one camera, provisional, measured to 56.9 deg off axis; the other three cameras use the same values). Geometry
v3 at pitch -15 deg, body boxes for the seat and for legs and footrest. Armrests, wheels, the rider's arms and the mounts are not modelled.

| Views | Unseen per side, 2-8 m, 0.1-0.8 m high |
|---|---|
| the 100 deg network views | 14.0 to 23.0 deg, at azimuth 66 to 90 |
| the whole lens | 0 at the sides |
| the lens within the measured 56.9 deg | 2.5 to 11.0 deg |

- The body boxes hide nothing at the sides; they add up to 2 deg straight ahead near the footrest at 2 m.
- **One front crop does not close the gap**: it leaves up to 7 deg at 2 m that only the rear camera sees.
- **Two small views per side do**: front 40 x 67 px at yaw 80, pitch -10; rear 38 x 74 px at yaw 84, pitch -14 (network scale, 161 px focal length).
  Together 4.9 % of one 384 x 288 view. These are minimum sizes without margin for context, mounting error or the network's stride.
- **About 60 % of the gap lies beyond the measured part of the lens.** The lens needs a calibration out to about 70 deg first.

## 4. Files under `/bigdata/chariot-ai-dev/dev/vector/`

| File | sha256 |
|---|---|
| scan.py | `22309b98043e2b5b45c232ca4ce55922b66ee62aa9f17aeeaa0329cb03b478ee` |
| coverage2.py | `35b956ab7e4776d02fde993061eeefe75df36861c4f19be25516711ee8d25b12` |
| crop.py | `1d5688620c5338b90462247afa70a8ed5d12dbf637a169746fe2d01418e964ca` |
| crop2.py | `81a5a844a9da60fb503989faae64cecab7c218f7166eb64c142ae8fde9677093` |
| carscan.py | `c1ef5da1cbf7abb02c0d3e45b11cf7999f6afc87bbfff99e8a10c9a333b8446b` |
| logs/crop2.log | `9bccb4f8fa7f2e5156089d2869c6c410d53b9c5a42e356a8f7e4cf8a3e405012` |
| logs/reader.log | `74817ac53db72dab92f9f31a1e04dbe6f81e6c492aabad6833c3213c6d38d6e7` |
| out/SCAN_SHA256SUMS | `074beb9990d654e6e6cd14bcb12ad9deb4ca8d4b77ed9b3ec40e4d8b43807951` |
