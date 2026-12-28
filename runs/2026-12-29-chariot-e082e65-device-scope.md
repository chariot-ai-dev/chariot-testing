# Run record: chariot-device on master e082e65 (device-scope), with the spatial and contracts graphs (step 4)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | chariot-tester, for subject s-42a1c9de step 4 |
| Procedure | chariot-skills `6092ecc` (main at the run), guides `build` and `practice`; the device rows follow the owner's request (the guides cover only Bazel components; see "Not in the guides") |
| Host | pascal (dev host), cores 0-4 (`taskset -c 0-4` on every row) |
| Master under test | chariot `e082e653a55444678ed489e78e3dfb3dbfab7115`, fresh clone |
| Locked sources | theia `d4f625747b4555b689c198aa2630e33cd717b8b7`, chariot-contracts `ca8e8bd117322c8ade4c3a0632878dd786086aea`, chariot-spatial `23213e0aa6d5f16c124d1effe46c38fb7fde2a19`, **chariot-device `80cc1d5413c8ad993a567a70183ba187d541ab46`** (new; no Bazel modules) |
| Profiles | `device-scope` (chariot-device only; no `edge_roots`), plus `spatial-scope` and `contracts-scope` to check that the graph is unchanged |
| Lock | `manifests/sources.lock.json` sha256 `787422538d35812c22edcc4fa0c1982bbc16e1be5c4cb4430ea69e46e89494ef` |
| Tools | Bazel 9.1.1; Python 3.10.12 (host), venv: wireviz 0.4.1, PyYAML 6.0.5, pillow 12.3.0, graphviz (py) 0.21, click 8.5.1; graphviz `dot` 2.43.0; KiCad / `kicad-cli` 9.0.9 (host, with its own `/usr/bin/python3` pcbnew); arduino-cli 0.32.2 (`~/bin`), cores arduino:avr 1.8.6 and esp32:esp32 3.3.3 (installed beforehand in `~/.arduino15`) |
| Supersedes | nothing |

Kind: verified evidence, run on the dev host. No board, no SITL, nothing flashed: the sketches are compiled only.

**What this run was not blind to.** The owner's request named the expected results (spatial-scope 47/58,
contracts-scope 80/90; ERC 0 on 11 sheets; 122 nets IDENTICAL; 10 sketches OK; the pcb UUID rewrite and the
compare method; 26 imported commits). Its subject note said what the filter-repo pass removed.

## Paths

All under `/bigdata/chariot-ai-dev/dev/tester/`. Logs are in `logs-e082e65/` (not in git), with the two checking
scripts (`hygiene.py`, `commitmap.py`). The clones are kept until the reviewer's PASS on step 4.

| What | Path |
|---|---|
| master clone, with `.bazelrc.host`, no `.bazelrc.user` | `chariot-e082e65` |
| clone-lock workspaces, new and empty | `ws-e082e65-device-scope`, `ws-e082e65-spatial-scope`, `ws-e082e65-contracts-scope` |
| venv for the device rows (gitignored `.venv/`) | `ws-e082e65-device-scope/chariot-device/.venv` |
| full-history clone of chariot-device (clone-lock fetches `--depth=1`) | `device-hist-80cc1d5` |
| the wc-hardware original, read only | `~/repo/chariot-ai-dev/proto-repos/wc-hardware` (HEAD b792402, `git status` clean before and after) |
| `TMPDIR`, exported for every row | `tmp` (holds arduino-cli's sketch cache and a KiCad cache, 4.1 MB) |

## Once per master (in `chariot-e082e65`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | `PASS validate`; `NOTE structural pass only…`; rc 0 | `107232f7b52480d2ba26bdffabca7919f2bc1a6986655736b28c8129b2e7f356` | PASS |
| 2 | `python3 scripts/lock.py generate --check` | `PASS generate --check`; rc 0 | `da56e1ac4bb4c837cb23b402fb4ebc52b2ec1ad376a17a5bd036308d13b9d485` | PASS |
| 3 | `git diff 74aa5b3 e082e65 -- lock.MODULE.bazel MODULE.bazel MODULE.bazel.lock` | empty: the three files are byte-identical to the previous master. The pin changes only `manifests/sources.lock.json` (+8 lines) and adds `manifests/profiles/device-scope.yaml` | | PASS: nothing in the Bazel build changes |
| 4 | `CHARIOT_BAZEL_TESTS=1 taskset -c 0-4 python3 -m unittest discover -s tests -v` | `Ran 60 tests`, `OK`; rc 0 | `7af1a4aaac12289caad06b6eafdcf355498ee82d483e5f7597ac2703088d5de8` | PASS |

## Once per profile

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 5d | `bash scripts/clone-lock.sh $D/ws-e082e65-device-scope device-scope`; `python3 scripts/lock.py check-checkout --workspace <same> --profile device-scope` | cloned chariot-device at 80cc1d5…; `PASS check-checkout` (no NOTE) | `6622f7651b433009f2f4b1ea9bc2b835ee53d42c35f88fdea459ebae04fe993b`, `903ea13202bd668835bd5d94bf85ccc35c3f4209461defaa0110ace93d37179c` | PASS |
| 6d | `python3 scripts/lock.py edges --profile device-scope` | `BLOCKED no edge roots…`, rc 2. Correct: chariot-device has no Bazel module, and the profile has no `edge_roots` | `92ac8d73c74b91bb52f41ce68d5695f751f1a8581016c2cb10bbb75a31249024` | BLOCKED, by design |
| 5s, 5c | clone-lock and check-checkout for `spatial-scope` and `contracts-scope` | theia d4f6257…, chariot-contracts ca8e8bd…, chariot-spatial 23213e0…; both `PASS check-checkout` with the expected theia `.bazelversion` NOTE | `04c4e5e2b85f9b4a01d25f9c92a8d824e27a1e63e52b2a00ad55ae70a5c0425e`/`005c1d994f3e72d00cc434ea80b8d9b8baea2c40ee489cd1c94f94665fe15868` (spatial), `d48d1e8fcf5d0b0ba29e65105d314e28fc644d069564f5b4ed9b9f9dbd46fc30`/`c1959417ba20b9cf652109f69731c29f88438d93d49bf1bad5f2912c7c344c1b` (contracts) | PASS |
| 6s | `python3 scripts/lock.py edges --profile spatial-scope` | **47 nodes (47 reachable), 58 edges**; spatial 22, contracts 6, theia 14; spatial->contracts 4, contracts->theia 1; `PASS edges`. Log byte-identical to 276a534's | `fce1446706d2ee7ec7147dd0615d16a8cfdce810ca62f840c49247433666b1b6` | PASS, unchanged |
| 6c | `python3 scripts/lock.py edges --profile contracts-scope` | **80 nodes (80 reachable), 90 edges**; contracts 26, theia 49; contracts->theia 6; `PASS edges` | `08441d170c81b0cba818a5ebe3c6915e18b2d91427b381b3429bf3ea54e1a980` | PASS, the guide's numbers after d4f6257 |
| 7 | `bazel shutdown` in the master clone | no server of mine left (`pgrep` on `dev/tester/` empty) | | done |

No cold G0 run: the Bazel build is unchanged (row 3), and chariot-device is not built by Bazel.

## chariot-device: generation (in `ws-e082e65-device-scope/chariot-device`)

Setup: `python3 -m venv .venv`; `.venv/bin/pip install --no-cache-dir 'wireviz==0.4.1' pyyaml pillow` (freeze:
`device-venv-freeze.txt` `a7aee6b671a1b7e3d900fcf0c4792b2e7e055a7a3d2d2ab23d52836ac12246a3`). `.venv/` is gitignored.

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 8 | `make docs`, `make wiring`, `make kicad`, `make cape`, `make cards` (one log each) | all rc 0. `git status --short` empty afterwards: every tracked generated file is reproduced byte for byte. Untracked, ignored only: `out/`, `hw/__pycache__/` | docs `2664a10cc5c0a57effeae8e3346c1dcd204dd402e086b7d8d0cf1f4a9c8aecd5`, wiring `17740313864f26758f8f9bbd8eb1618eb837f46bc048ba7181c45f10affeeb04`, kicad `e498f72da29521ebed497c37d919b1d6fef875946c5419eb62ca3a7f6fb702da`, cape `c5cddb211fffd33d05b7e1193f209ba9d3fc4b2b6765ad1a04de0257b4649ede`, cards `19eaa398218cf1b3688f9e043ae2b06118aacadaf8a62e79ea83af8a9253bea1` | PASS |
| 9 | ERC and netlist (from `make kicad`: `hw/gen_kicad.py && hw/check_kicad.py`) | `kicad: wrote 11 sheets, 149 symbols`; **`ERC: 0 violations on 11 sheets`**; **`netlist: 122 nets / 588 pins in design, 122 nets in KiCad: IDENTICAL`** | kicad log `e498f72da29521ebed497c37d919b1d6fef875946c5419eb62ca3a7f6fb702da` | PASS |
| 10 | `PATH=$HOME/bin:$PATH make experiments` | **10 of 10 compile**: Uno 01-motor-bts7960, 02-gated-drive, 03-brake-driver, 04-estop-vbat, 05-imu-i2c, 07-loadcell-hx711, 08-gps-uart; ESP32-C3 06-imu-spi-lsm6ds3, 07-loadcell-hx711, 08-gps-uart; rc 0. The sketches include only core libraries (`Arduino.h`, `Wire.h`, `SPI.h`, `SoftwareSerial.h`). Tree clean | `e993541478a617f3535d49b0067d6742d38e5ab8dc5a86ded4a076c5aa8a2add` | PASS (compile only) |
| 11 | `make pcb` (`/usr/bin/python3 hw/gen_pcb.py`, KiCad's pcbnew) | `pcb: 87 footprints, 83 nets, 212 unrouted connections, 0 DRC errors besides unrouted`; rc 0. It rewrites `kicad/cape-dev/wc-cape-dev.kicad_pcb` only (10511 lines +/-, sha256 `4bab7ec261faef5af451cefc4db83c3be07d798a7983b80042c01d110a99ea30` -> `a694bc475cd7df5dc74e81b36a5c05581220b62c3011b5264b27027de34faf58`) | `04e6390214fe9d0dcf6aae304fa7a948576c36beab27e3306d0d97c592873970` | PASS, after normalising |
| 11a | compare: UUIDs (`[0-9a-f]{8}-…-[0-9a-f]{12}`) replaced by `UUID`, lines sorted (`LC_ALL=C sort`), HEAD vs new | **IDENTICAL** (24591 lines, 2293 with UUIDs; the diff file is empty, sha256 `e3b0c442…b855`) | | PASS |
| 11b | the same, UUIDs replaced but **not** sorted | 14064 differing lines: KiCad orders the items by UUID, so fresh UUIDs reorder them. The board is the same only as a set of lines | | recorded |
| 11c | `git checkout -- kicad/cape-dev/wc-cape-dev.kicad_pcb` | sha256 back to `4bab7ec261faef5af451cefc4db83c3be07d798a7983b80042c01d110a99ea30` (= HEAD); `git status` clean | | done |

**Host files the tools wrote outside the two roots:** arduino-cli rewrote `~/.arduino15/inventory.yaml` (at the
end of row 10), and KiCad rewrote `~/.config/kicad/9.0/kicad_common.json` (rows 8, 11 or my `kicad-cli version`).
Neither file is part of the build, but both are writes the practice rule does not foresee.

**Host inputs the device build depends on** (none of them pinned by the lock): KiCad 9.0.9 and its footprint library
`/usr/share/kicad/footprints` and template; graphviz `dot`; arduino-cli and the two cores in `~/.arduino15`; the venv
from PyPI (wireviz pinned to 0.4.1; PyYAML and pillow unpinned).

## chariot-device: history hygiene (all of its history)

On `device-hist-80cc1d5` (full clone, all refs): 31 commits, 316 distinct blobs. `hygiene.py` reads every blob of
every commit and every commit message. It prints counts and file names only, never a match. Output
`device-history-hygiene.txt` `4f37b9788c910056e2fe01c6fbd7dda8694a16d6f3b685e39bcf2c776cdfe2f3`.

| Check | Result | Class |
|---|---|---|
| claude.ai links | **no link** in any blob or message. The word "claude.ai" appears in 2 files from 5d7d627 on: `MIGRATION.md` ("one private claude.ai artifact link" removed) and `docs/migration/wc-hardware-b792402.replace`. The `.replace` file holds a placeholder (`<the private claude.ai artifact link>`) and a **regex** for the trailer (`https://claude\.ai/…`, ending in a quantifier, longest alphanumeric run 7): a pattern, not a session id | PASS |
| `/home/<user>` and `/Users/<user>` paths | none in any blob or message. The `.replace` file writes the path as `file:///home/<user>/…` (checked: the segment is the literal `<user>`) | PASS |
| keys and secrets (PEM private keys, ssh keys, AWS, GitHub, Slack, Anthropic/OpenAI, Google keys, password/token assignments) | none in any blob or message | PASS |
| key-like file names (`*.pem`, `*.key`, `*.p12`, `id_rsa`, `.env` …) over all history | none | PASS |
| binaries (a NUL in the first 8000 bytes) over all history | **0 binary blobs** | PASS |
| `Claude-Session:` trailers | none in any commit message (and none at the start of a line in any blob) | PASS |

## chariot-device: the commit map (`docs/migration/wc-hardware-b792402.commit-map`)

`commitmap.py` against the wc-hardware original. Output `device-commit-map.txt`
`eecd55b97025c2c3bbda9a2b45ccfdbd70410e36169e2edce2ebfefb61d99279`.

| Check | Result | Class |
|---|---|---|
| rows | 26; 26 distinct old, 26 distinct new | PASS |
| coverage | the old column is exactly `git rev-list b792402` of wc-hardware (26 commits) | PASS |
| each row | the new sha exists in chariot-device, is an ancestor of 80cc1d5, and has the same author name, author email, author date and subject as the original: **26 of 26 OK, 0 mismatching**. The old head b792402 maps to 952773244b69 | PASS |
| the rest | 31 commits in 80cc1d5's history = 26 mapped + 5 made after the import (d2cfea9 skeleton, 1f20ba9 restructure, 47ab163 merge of the filtered history, 5d7d627 MIGRATION/CI/maps, 80cc1d5 README) | recorded |

Not checked: committer fields (filter-repo rewrites them) and tree equality between old and new commits (the
paths were moved by `wc-hardware-b792402.paths`).

## Not in the guides

The rows for a non-Bazel component (venv, make targets, KiCad, arduino-cli, history hygiene, commit map) come from
the owner's request, not from guide `build` or `practice`. They are noted on s-bf221f97.

## Scope and what this is not

- VT-01 rows for `device-scope` (lock and checkout only; its graph is BLOCKED by design), and a check that the
  spatial and contracts graphs did not change. No G0 claim for chariot-device: its build uses host KiCad,
  graphviz, arduino-cli and cores and an unpinned venv.
- The sketches were compiled, not flashed. No board was touched.
- Not run: `make all` as one target (its parts were run one by one), the CI job itself, licence review.
