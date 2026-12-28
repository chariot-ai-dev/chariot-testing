# Run record: VT-01 spatial-scope and contracts-scope, VT-02 spatial consumer fixtures, on chariot main 99e1d04

| | |
|---|---|
| Date | 2026-12-28 |
| Run by | chariot-tester, for subject s-42a1c9de step 3 |
| Procedure | chariot-skills `740dc959e34665cfb4e5322b16faf9439baffd63`, guides `build` and `practice` |
| Host | pascal (dev host), cores 0-4 (`taskset -c 0-4`, `--jobs=5` on every Bazel build) |
| Master under test | chariot `99e1d041eea110cfc2346d4ed815608a382e35a7` (main HEAD at the run), fresh clones |
| Locked sources | theia `ea17965d32631facad07451e726f122dc6a1e63c`, chariot-contracts `84522a9168a8d3fedb673353755ff739c4e29ebb`, chariot-spatial `4bed8537f3decfa589d911af4f651646bc9b7d16` |
| Profiles | `spatial-scope` (theia, chariot-contracts, chariot-spatial; roots `@chariot_spatial//...`), `contracts-scope` (theia, chariot-contracts; roots `@chariot_contracts//...`) |
| Lock | `manifests/sources.lock.json` sha256 `822c82cef1e0e5f6e10fc4917be48da31092b604bc47b130ec040d34c7c484da` |
| Tools | Bazel 9.1.1; Python 3.10.12, pyyaml 5.4.1, jsonschema 4.21.1; artheia = theia gitlink `7f78e984e3ba992859881c8c5a2f54a51324d818` (not run directly: no codegen regenerated here) |
| Supersedes | nothing |

Kind: verified evidence, run on the dev host. Nothing here was run in the SITL or on a board.

**What this run was not blind to.** The owner (chariot) sent its own numbers before the run (spatial-scope 59 nodes,
71 edges, spatial->contracts 4, spatial->theia 1, contracts->theia 1; contracts-scope 79/89, contracts 26, theia
48, contracts->theia 6; 60 tests) and named the cases U2, F1 and F2 for the negative control. The guide's expected
numbers are master 304f3b1's; the new ones below are findings, not errors.

## Paths

Logs in `/bigdata/chariot-ai-dev/dev/tester/logs-99e1d04/` (not in git). All of these stay until the reviewer's
PASS on this record, then the cold roots and clones are deleted (guide `build`, practice "What may be deleted").

| What | Path |
|---|---|
| clone for the VT-01 rows, with `.bazelrc.host` | `/bigdata/chariot-ai-dev/dev/tester/chariot-99e1d04` |
| clone-lock workspaces, one per profile, empty before | `dev/tester/ws-99e1d04-spatial-scope`, `dev/tester/ws-99e1d04-contracts-scope` |
| cold clone, no `.bazelrc.host`, no `.bazelrc.user` | `dev/tester/cold-99e1d04` |
| cold output roots, one per target set, absent before (the script refuses an existing one) | `/bigdata/chariot-ai-dev/bazel/cold-99e1d04-spatial` (598 MB), `/bigdata/chariot-ai-dev/bazel/cold-99e1d04-contracts` (610 MB) |
| negative control: scratch copy of chariot-spatial, and a third master clone with the overlay | `dev/tester/neg-spatial-4bed853`, `dev/tester/neg-99e1d04` |
| `TMPDIR` | `dev/tester/tmp` (made before the first row; empty after) |

Every row ran as `taskset -c 0-4 <cmd> 2>&1 | tee <log>` under `set -o pipefail`; the rc is `PIPESTATUS[0]`.

## VT-01: lock rows (in `chariot-99e1d04`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | `PASS validate`; `NOTE structural pass only…`; rc 0 (same output both times) | `107232f7b52480d2ba26bdffabca7919f2bc1a6986655736b28c8129b2e7f356` | PASS |
| 2 | `python3 scripts/lock.py generate --check` | `PASS generate --check`; rc 0 | `da56e1ac4bb4c837cb23b402fb4ebc52b2ec1ad376a17a5bd036308d13b9d485` | PASS |
| 3s | `bash scripts/clone-lock.sh …/ws-99e1d04-spatial-scope spatial-scope`; `python3 scripts/lock.py check-checkout --workspace <same> --profile spatial-scope` | cloned theia ea17965…, chariot-contracts 84522a9…, chariot-spatial 4bed853…; `PASS check-checkout` with the expected theia `.bazelversion` NOTE; rc 0 | `e2a028e23060162398e6f6110717175594b6d098f24d6cc6567aef803fdbe938`, `54e5c45023d0374494c6ae94d7b33b18436272bdbeb7526cef08a471955db10a` | PASS |
| 3c | the same for `contracts-scope` in `…/ws-99e1d04-contracts-scope` | cloned theia ea17965…, chariot-contracts 84522a9…; `PASS check-checkout`, same NOTE; rc 0 | `74f3a1bf9b0e6d02687537dfb81cbb0f894a9a84d8e34a6280d8f8b7c686e6ac`, `531f8035207cd854c0fdb4db49832dd6fd8e9ac71291a03d68ef1850e5fb2ed9` | PASS |
| 4s | `python3 scripts/lock.py edges --profile spatial-scope` | roots `@chariot_spatial//...`; **59 nodes (59 reachable), 71 edges**; reachable per source chariot-spatial 22, chariot-contracts 6, theia 23; cross-source **spatial->contracts 4, spatial->theia 1, contracts->theia 1**; `PASS edges`; rc 0 | `441b8e68407ab62ca39e2fc9f50b59ac739f7adcb138a1e89b551ffcbb1aa090` | PASS; owner's numbers confirmed |
| 4c | `python3 scripts/lock.py edges --profile contracts-scope` | roots `@chariot_contracts//...`; **79 nodes (79 reachable), 89 edges**; contracts 26, theia 48; **contracts->theia 6**; `PASS edges`; rc 0. Changed from 304f3b1 (66/71, 13/48, 3): the SPR schema in contracts 84522a9 | `527cae29…6e1` | PASS; owner's numbers confirmed |
| 5 | `TMPDIR=/bigdata/chariot-ai-dev/dev/tester/tmp CHARIOT_BAZEL_TESTS=1 python3 -m unittest discover -s tests -v` | `Ran 60 tests`, `OK` (0 skipped); rc 0 | `ebbe06698208975a5ea14ca90fd49c407708cb1a4d51124a8778fd4f68d50b46` | PASS |
| 6 | `bazel shutdown` in the clone (server started by rows 4 and 5) | no server left on `dev/tester/` or `cold-99e1d04` paths (`pgrep` empty) | | done |

## G0: hermetic cold checks (in `cold-99e1d04`)

Command, per target set, with `R` a new root:
`env -i HOME=$HOME USER=$USER PATH=/usr/local/bin:/usr/bin:/bin taskset -c 0-4 bazel --nohome_rc --nosystem_rc --output_user_root=$R test --repository_cache= --disk_cache= --remote_cache= --nocache_test_results --jobs=5 <targets>`,
then `bazel --nohome_rc --nosystem_rc --output_user_root=$R shutdown` in the same clone.

| # | Targets, root | Result | Log sha256 | Class |
|---|---|---|---|---|
| 7 | `@chariot_spatial//test:all`, `bazel/cold-99e1d04-spatial` | 5 of 5 PASSED: spr_compat_test, spr_frame_test, spr_range_test, spr_terrain_test, spr_vt02_test. **781 total actions** (303 internal, 483 linux-sandbox), 183 s; rc 0; zero `remote` lines; the only rc warning is the expected `/etc/bazel.bazelrc` "no longer being read" | `772f4db2cecefe57e7e2e8c51807caef97b59df9b8d4de2c5b8a963d21c42012` | **PASS: hermetic for `@chariot_spatial//test:all`** at 99e1d04 |
| 8 | `@chariot_contracts//test:all`, `bazel/cold-99e1d04-contracts` | 2 of 2 PASSED: spr_wire_test, wire_test. **748 total actions** (284 internal, 466 linux-sandbox), 173 s; rc 0; zero `remote` lines; same expected warning | `7d33ad0875517a7b0308b4735a625ee61a06e70ac91ccd6e102036986b7f7f45` | **PASS: hermetic for `@chariot_contracts//test:all`** at 99e1d04 |
| 9 | `env -i PATH=/usr/local/bin:/usr/bin:/bin sh -c 'command -v nanopb_generator nanopb_generator.py protoc'` | prints nothing, rc 127: no host nanopb or protoc on the clean PATH | | PASS |
| 10 | `git status --short --ignored` in `cold-99e1d04` after both runs | only Bazel's convenience links; `MODULE.bazel.lock` unchanged (error mode held) | | PASS |

The action counts differ from the guide's 737 (304f3b1, `wire_test` alone): different pins and different targets.

## VT-02: spr_vt02_test, pinned build (from row 7)

`test.log` copied out of the cold root: `logs-99e1d04/testlogs-spatial/external/chariot_spatial+/test/spr_vt02_test/test.log`,
sha256 `ec506c3de1952b9ac286ae0f4e9d776972740011ae2fab6f19e852bd741d8714`. Verdict line:
`spr_vt02_test: PASS, 3 GAP (see the record)`.

| Case | What | Result |
|---|---|---|
| V0 | valid WC frame | accepted |
| V1 | known cell (2.35, -1.15) m | (103, 68) and back to (2.350, -1.150) |
| V5 | unseen rows stay unknown | 1600 of 1600 unknown in every layer |
| D1 | WC grid 159 wide (header and chunk) | refused: layer 1 size |
| D2 | chunk height != header height | refused: chunk grid != header grid |
| U1 | resolution 10 (cm written as m) | refused: wc grid is not 160x160 at 0.10 m |
| U2 | chunk resolution 0.40 != header 0.10 | refused: chunk resolution/origin != header grid |
| F1 | chunk origin x one cell off the header | refused: chunk resolution/origin != header grid |
| F2 | chunk origin y mirrored (y right, not left) | refused: chunk resolution/origin != header grid |
| C1 | chunk stamp 1 ns after the header's | refused: chunk seq/stamp != header |
| C2 | chunk seq != header seq (another frame) | refused: chunk seq/stamp != header |
| C3 | chunk is not an SPR chunk (magic) | refused: chunk magic |
| C4 | major version 1 | refused: chunk version major 1 |
| P1 | profile unset | refused: unknown profile 0 |
| P2 | ROAD profile on the WC grid | refused: road grid is not 200x200 at 0.40 m |
| K1 | class FLOOR on an unseen cell | refused: layer 2 has a value on unseen cell 24803 |
| S | source SIM_TRUTH | accepted, source 1 passed on (motion policy decides) |
| S | source REPLAY | accepted, source 2 passed on (motion policy decides) |
| S | source past the enum (9) | accepted, source 9 passed on (motion policy decides) |
| G1 | origin in ENU metres, not base_link | GAP: accepted, the schema cannot carry the difference |
| G2 | stamp in simulation time (12.5 s), not CLOCK_REALTIME | GAP: accepted, the schema cannot carry the difference |
| G3 | made with another camera calibration | GAP: accepted, the schema cannot carry the difference |

22 cases: 3 valid cases accepted with the right values, 13 malformed frames refused, 3 source cases passed on, 3
GAPs. Class: **PASS for the 19 cases the schema can decide; the 3 GAPs are open** (the test names them as such and
points to "the record"; this run does not judge them).

## VT-02 negative control (developer overlay: **not evidence of the pin**)

The check was removed in a scratch copy, so this proves only that the fixtures notice its absence. It says nothing
about chariot-spatial 4bed853 as pinned.

| # | Step | Result |
|---|---|---|
| 11 | `cp -a` of the clone-lock checkout of chariot-spatial 4bed853 to `dev/tester/neg-spatial-4bed853`; deleted `spr/spr_frame.cc` lines 29-32 (the comment and the `resolution_m`/`origin_x_m`/`origin_y_m` comparison returning "chunk resolution/origin != header grid") | diff saved as `logs-99e1d04/neg-control.diff`, sha256 `400eecfcf1308314b60e89fe6af168e53af7b43291bd4bcfa8cea778e2b80c57` (4 lines removed, nothing else) |
| 12 | third clone `neg-99e1d04` at 99e1d04 with `.bazelrc.host`; `python3 scripts/lock.py dev-flags --dev chariot-spatial=/bigdata/chariot-ai-dev/dev/tester/neg-spatial-4bed853 > .bazelrc.user` | `--override_module=chariot_spatial=<copy>`, `--lockfile_mode=update` |
| 13 | `taskset -c 0-4 bazel test --jobs=5 --nocache_test_results --test_output=all @chariot_spatial//test:spr_vt02_test` (shared root `bazel/root`) | `spr_vt02_test: 3 FAIL, 3 GAP`; **U2, F1, F2 -> ACCEPTED (wrong)**; the other 19 case lines are identical to the pinned log (`diff` shows only those 3); test FAILED, bazel rc 3, 748 total actions. Log sha256 `957ae4d80cc108ca8bf92e6c76919db5e3ff8e8401fefb56d215b4c6d022f067` |
| 14 | `bazel shutdown`; `rm .bazelrc.user`; `git checkout MODULE.bazel.lock` | lockfile had not changed; clone clean apart from ignored files | 

Class: **PASS as a control**. U2, F1 and F2 fail without the check, and only those.

## Other test logs (row 7 and 8, sha256)

| Log | sha256 |
|---|---|
| spr_compat_test | `35aa4184e8f326a264275ed2044b271fe2aa078100c034d4cc17a7f89a461a1d` |
| spr_frame_test | `36da32856c5bcdee693a1efcce6723895593404df027950bbcb8265fed28c068` |
| spr_range_test | `c7c99431469f34bc20f5aa1da2a5bf868ebc75d1d757d94945388c415f967df7` |
| spr_terrain_test | `98be36074b996b4851eeda209ef0d2cee1fab7f9deb3e6b78dc1a59fa390c3ca` |
| spr_wire_test | `8b1a901562ce33666bdc47fc0482fcac7cc9a4d04dce9d5f2cd9784359ba26c1` |
| wire_test | `7b74fd261970d75e52a6e07000989538f43ad7335c639dcf4fb5976c1a889af4` |

## Scope and what this is not

- VT-01 for `spatial-scope` and `contracts-scope` at 99e1d04, and VT-02 for spatial's consumer fixtures. Not
  V1/V2/V3, not a board, not the SITL.
- G0 is claimed for `@chariot_spatial//test:all` and `@chariot_contracts//test:all` only.
- The three VT-02 GAPs (G1-G3) are open: this run records them and does not close them.
- Not run: `generate --profile` comparisons, edges negative controls, codegen regeneration, licence acceptance,
  the private-checkout CI job.
- Slip: the first attempt at the cold loop failed on shell word-splitting before it ran anything (nothing was
  created; checked). Rows 7-8 are the second attempt.
