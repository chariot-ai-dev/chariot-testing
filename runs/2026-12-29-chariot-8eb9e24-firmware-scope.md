# Run record: chariot main 8eb9e24, firmware-scope: checkout, R5F hil build, joystick host tests (step 5)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | chariot-tester, for subject s-42a1c9de step 5 (chariot's request: checkout, one hil build, the joystick host tests) |
| Procedure | chariot-skills `ad1d981` (main at the run), guide `build` for the lock rows. chariot `scripts/README.md` ("Firmware pins"). For the build, chariot-firmware `build/README.md` at `c44585f` **only**, as asked |
| Host | pascal (dev host), cores 0-4 (`taskset -c 0-4`; the container ran with `CPUSET=0-4`) |
| Master under test | chariot `8eb9e24b369d87706a38d9069696434fddc01d6f`, fresh clone with `.bazelrc.host` |
| Profile | `firmware-scope`: chariot-firmware `c44585ffcbb8e9778431b1724837c1dd4f006636`, ardupilot `10729151834d01cbd1811f60bae24b596ec47ff6`, zephyr `acd7993b39535ef8730fc00f27bbec49438218ec`, cmsis `512cc7e8…`, cmsis_6 `1c1840af…`, hal_ti `53c80140…`, libmetal `77237e97…`, open-amp `01032a8a…` (the last five are role `external`, consumer chariot-firmware) |
| Lock | `manifests/sources.lock.json` sha256 `4bf5ba6f2cc995ea07dd036c5181faef80e8dceacdc790fd3471ef2717f94fcf` |
| Container | `perotheia/ardupilot-ai64:v4.5.0`, image id `sha256:fc9cb5a5b76a72976621ae9fd85da84bbf30201c579d08d0c562548306f18de4` (as `inputs.lock` says). The archive is chariot's, read only: `dev/chariot/r5f-build/image/ardupilot-ai64-v4.5.0.tar`, sha256 `ab9e4ee3b89503321d82f646bfbcc0bc3ecb361d48af65080627094bdf84798c`, equal to its `SHA256SUMS`. Its `manifest.json` names config `fc9cb5a5…` and tag `perotheia/ardupilot-ai64:v4.5.0` |
| Tools | Bazel 9.1.1; Python 3.10.12; host gcc 11 for the joystick tests; docker |
| Supersedes | nothing |

Kind: verified evidence, run on the dev host. **No board, no flashing, no image loaded anywhere.** Only the `hil`
variant was built. The joystick and ArduPilot pins tested here **predate the safety fixes in work**: the
independent review's defects are open at these commits (see "Scope").

**What this run was not blind to.** Chariot named the expected ELF hash (`e0c86f43…`), the embed commit, and its own
112/112 tests and check-inputs. The README lists the hashes it expects.

## Paths

All under `/bigdata/chariot-ai-dev/dev/tester/`. Logs are in `logs-8eb9e24/` (not in git). The trees are kept until the
reviewer's PASS.

| What | Path |
|---|---|
| master clone | `chariot-8eb9e24` |
| clone-lock workspaces | `ws-8eb9e24-firmware-scope` (8 sources), `ws-8eb9e24-device-scope` (for the geometry cases) |
| the firmware's own work directory (`fetch.sh`) | `fw-work-8eb9e24` (1.8 GB) |
| build output | `fw-out-8eb9e24-hil` (382 MB: ELF, `.config`, devicetree, `BUILD-INFO`, `SHA256SUMS`, `build.log`, tree) |
| `TMPDIR` | `tmp` |

## Lock rows (in `chariot-8eb9e24`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | `PASS validate`, with the structural-pass NOTE | `107232f7b52480d2ba26bdffabca7919f2bc1a6986655736b28c8129b2e7f356` | PASS |
| 2 | `python3 scripts/lock.py generate --check` | `PASS generate --check` | `da56e1ac4bb4c837cb23b402fb4ebc52b2ec1ad376a17a5bd036308d13b9d485` | PASS |
| 3 | `bash scripts/clone-lock.sh $D/ws-8eb9e24-firmware-scope firmware-scope` | all 8 sources cloned at their locked commits. ArduPilot's `modules/zephyr` is left empty, as the inventory requires | `ae14382517b4f291e031daafb0e92f21be1078cbf471c17135bf3f825f8a6dc8` | PASS |
| 4 | `python3 scripts/lock.py check-checkout --workspace <3> --profile firmware-scope` | `PASS check-checkout`. Two NOTEs: the Zephyr tag (v4.5.0, `d6e5dc6a…`) and the container image are pinned only in chariot-firmware's `build/inputs.lock` | `ded7867dee3e964ac7335c69ba0e58ec7a0cbcdc04471bea382ace84e9530b0c` | PASS |
| 5 | `python3 scripts/lock.py check-inputs --firmware <3>/chariot-firmware` | `PASS check-inputs`, with the same two NOTEs | `289ef0601eb470117b54931db364aebcf342cafb59311384098caa05d531439e` | PASS |
| 6 | clone-lock and check-checkout for `device-scope` (chariot-device `b63f74e7599ae1e04204028aab82f89bdedd4549`) | `PASS check-checkout` | `7b744ba636e2d99883458e52331b784f48cc5b9f0b3101db8d857cbeea58ca74`, `1f6cfbfd856cf80ed935412a17e85f179f86793d573248650c3fb03fc71c4973` | PASS |
| 7 | `python3 scripts/geometry.py verify`; `geometry.py generate --device <6>/chariot-device --check` | `geometry: verify ok`; `geometry: up to date (chariot-device b63f74e…)` | `453da3ba4625b1745ac7ef98b6b1c7060e0d77e853bbb7ad2fedf9477366b9d1`, `6d028d1378e3acb07a06ba59cbc32026e211c086829069dbcad40d1d06f6c211` | PASS |
| 8 | `CHARIOT_BAZEL_TESTS=1 CHARIOT_DEVICE_DIR=<6>/chariot-device CHARIOT_ARDUPILOT_DIR=<3>/ardupilot python3 -m unittest discover -s tests -v` | **`Ran 112 tests`, `OK`, 0 skipped**. That includes the geometry case that the fork at 1072915 drifts in both fields | `84ce00edbc18b3700fac6ce913df88b9353dde70de0ed39b10716214ee90a149` | PASS |
| 9 | `bazel shutdown` | done | | |

## The R5F build (in `ws-8eb9e24-firmware-scope/chariot-firmware`, by its `build/README.md`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 10 | `build/fetch.sh --image-archive <chariot's archive, read only> $D/fw-work-8eb9e24` | `Loaded image: perotheia/ardupilot-ai64:v4.5.0` (the image was already loaded, with the same id); **`fetch: 18 inputs match inputs.lock`**; rc 0. ArduPilot and Zephyr in the work directory are at 1072915 and acd7993, clean | `d5bcda3977d6506fbcfa6ab11e0c1a5ec3cb2be5176f20217a31d0fc2a3c0c14` | PASS |
| 11 | `CPUSET=0-4 build/build.sh --variant hil --embed-commit 4e256ff74bb15a2c5fc9e7b679a445f3d92c9c7b --out $D/fw-out-8eb9e24-hil $D/fw-work-8eb9e24` | rc 0, 957 s (1077 steps). `build.sh` reran the fetch check (18 match). `BUILD-INFO`: `variant: hil`, `effect: simulation: no motor bridge, drives no pin`, `ardupilot: 1072915…`, `embedded id: 4e256ff… (NOT the commit that was built)`, `inputs.lock: 70b0e95e…`. CMake used `ZEPHYR_BASE /ws/zephyr`, the pinned fork | `9fd8af1113eb71184deac057250c48676cea0579d66a1ccc2b15c4fda72db787`; `BUILD-INFO` `402fcffba85a04bbdc83a719c4ac0e2f4b69f996ecc30823c5ac6a333c11c6bf`; tree log `9c2a41a59816e805de8a53cecb02fc4f09ac872f9e639ee2859cf0feaabd3396` | PASS |
| 12 | `sha256sum ardurover-ai64-main_r5f1_0-hil.elf` | **`e0c86f437381a961c54b5600d96339fa70b99301c5e3b88cc9ecaef2efe763c4`**, equal to the surviving reference as the README gives it, byte for byte. `hil.config` `0f713b92…`, `hil.dts` `0c73b8e4…` (`SHA256SUMS` `dfba06fb2ef1eb7f4e2d297f1a47c379e5cbb848b7edc58d41bcb9a32420dceb`) | | **PASS: the reference is reproduced** |
| 13 | what the hil image contains, read by me (`hil.config`, the source guards, `nm`) | `# CONFIG_AP_HAL_ZEPHYR_MOTOR_BRIDGE is not set`. `MotorBridge.cpp` is under `#if … defined(CONFIG_AP_HAL_ZEPHYR_MOTOR_BRIDGE)`, and in its `#else` only an empty `ap_motor_bridge_latch_hard()` stub is built. `nm`: no motor-bridge function besides that stub. The devicetree still holds the `/motor-bridge` node, with its PWMs, enable and brake GPIOs (`CONFIG_DT_HAS_ARDUPILOT_MOTOR_BRIDGE_ENABLED=y`), and Zephyr's ehrpwm driver is linked (13 symbols). No ArduPilot code drives them in this variant | `hil.config` copied to the log folder | consistent with `BUILD-INFO`; see note 3 below |

The chariot-firmware clone, ArduPilot and Zephyr were clean after the build. My container is gone.

**Shared cores.** From 8 minutes into my build, a second build container ran on cores 0-4: chariot's (mounts
under `dev/chariot`). That is why it took 957 s, not the README's 5 to 9 minutes. The result does not depend on it.

## Joystick host tests (chariot-firmware `c44585f`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 14 | `make -C joystick/test test` (gcc 11, `-std=c11 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined`) | rc 0. `test_frame`: **27 checks, 0 failed**. `test_core`: **3037 checks, 0 failed**. 32 named tests `ok`. **No ASan or UBSan report.** Only the ignored `joystick/test/build/` was left behind | `64577fc00099e3c13d068a69f8d69841ec44228be269808e8e13c8687af772bc` | PASS, host logic only |

## README notes (asked for; not fixed by me)

1. **`build/README.md` step 1** gives `--image-archive ardupilot-ai64-v4.5.0.tar` with no path. It does not say where
   the archive lives (here `dev/chariot/r5f-build/image/`), how to check it against its `SHA256SUMS`, or that
   `fetch.sh WORKDIR` alone is enough when the image is already loaded. `--image-archive` runs `docker load` into the
   host's shared docker store. Here that was harmless, because it is the same id, but it is a write a tester
   might not expect.
2. **Build time:** "5 to 9 minutes" on five cores. 957 s here, with a second build on the same cores. Say that
   the figure holds for an idle host.
3. **"no motor bridge, drives no pin"** (`BUILD-INFO`, README table). It is true of ArduPilot's motor-bridge code,
   which is configured out. But the devicetree still declares the motor-bridge PWMs and enable and brake GPIOs, and
   Zephyr's PWM driver is in the image. `build.sh` checks only `CONFIG_AP_HAL_ZEPHYR_MOTOR_BRIDGE`. If "drives no
   pin" is a safety claim, either check it (for example that no PWM channel is started), or word it as "no motor
   bridge code".
4. **`compare.py REFERENCE REBUILT`** is described, but the README does not say where the reference ELF is kept.
   It was not needed here, because the whole files are equal.
5. **Disk:** "about 5 GB". Here 1.8 GB work directory + 382 MB output, plus the 0.68 GB archive that is already on disk.
6. The skill (chariot-skills `ad1d981`): guide `build` has nothing on firmware-scope, external sources, docker or
   `inputs.lock`. The procedure exists only in chariot's `scripts/README.md` and chariot-firmware's `build/README.md`.
   Noted on s-bf221f97.

## Scope and what this is not

- **Not a safety result for the joystick link.** The host tests exercise `logic/` on the host. At `c44585f` (stick)
  and ardupilot `1072915` (receiver), the defects that the independent review found are not fixed. The receiver
  fixes are local commits on top of 1072915 (head `9195853`). The owner's rule is that after a motor stop the brakes
  stay on until a person releases them. These tests do not show that. A second, shorter run follows once those
  pins move.
- The hil image's simulated chair uses track 0.56 m (`SIM_ChairPlant.h`, as the README says). The owner's
  measurement is 0.565 m, and geometry v4 is in work.
- Not built: any variant other than `hil`. Not run: the image on any board, SITL, `compare.py`, a second clean
  build (the README's two-build agreement is chariot's), the joystick's ESP-IDF build, and the frame-spec endpoint
  check (5a's own item).
