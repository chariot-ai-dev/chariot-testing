# Run record r2: corrections to the preparation for step 2 (timing, counts, coverage)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | vector |
| Supersedes | `2026-12-29-objects3d-dae90e9-step2-preparation.md` (216c301), **sections 1 and 3 where stated below** |
| Why | codex's review of s-03e95497 step 1 |
| Host | the dev host, CPU only. No CARLA, no new recordings |

## 1. Timing: "in the simulator" is a hypothesis

- The original said the recorder saves only the image whose frame number equals the tick. **That is wrong**: `recorder/sensor.py` drops older frames and accepts
  any frame number **at least** as large as the one asked for. A later image could pass unnoticed.
- What stands: rows are two ticks (0.10 s) apart and the cache fits its own row, so a whole-row slip is unlikely; the teleported chair recordings show
  no comparable full step of 0.75 m in the eight usable passes.
- So the lag of about 0.05 s is an estimate for the physics-driven recordings, and the simulator as its source is unproved. A controlled run is **NOT RUN**.

## 2. Counts, more exactly

- 60 (Town02) and 12 (Town05) are targets **per pass, added up**; an object seen in two passes counts twice.
- A frame counts as "with people / vehicles" when at least 20 sampled pixels over all cameras (every 4th pixel) show the class within 8 m.
- Vehicle pixels that no truth box explains were called traffic. That they moved is **not shown**.
- The recordings support no detection score for people or vehicles. For the existing learned chair masks only Town02 is held out.

## 3. Coverage: both sides, and crops rounded up

Same provisional lens and nominal geometry, 2-8 m, 0.1-0.8 m high, 0.5 deg steps. The original sampled the left side only. Per side:

| | Left | Right |
|---|---|---|
| directions the network views miss and the lens sees | 880 | 880 |
| of these, **no camera within the measured 56.9 deg** | 249 (28.3 %) | 249 (28.3 %) |
| the front camera alone misses up to | 7 deg | 8 deg |
| missed by 40 x 67 + 38 x 74 px (original sizes) | 12, at 2 m, 0.8 m high, 66-71.5 deg | 12, the same |
| missed by **40 x 68 + 38 x 74 px** | **0** | **0** |

- "About 60 % of the gap lies beyond the measured lens" is **withdrawn**: it was the share of what one left camera sees, not of the gap. The figure is 28.3 %.
- The exact need is 39.90 x 67.24 and 37.79 x 73.75 px; the original rounded to nearest. The two views take 5.0 % of one 384 x 288 view.
- This covers the sampled directions without any margin. The lens, the occlusion and the camera positions are still to be measured.

Script `crop3.py` `b19fa9b6a4942211bc04721e1a21a13523fbcf5c6c2ae111e9d6a96c0a37caa0`, output `logs/crop3.log` `a42ce6e1e89a47e866fe5bfb99cae7b869edd74bc64ab53fe25e29deb0e374f9`, under `/bigdata/chariot-ai-dev/dev/vector/`.
