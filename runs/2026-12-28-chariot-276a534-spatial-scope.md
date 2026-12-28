# Run record: VT-01 spatial-scope and contracts-scope, G0, VT-02 and UBSan on chariot main 276a534 (step 3 r3)

| | |
|---|---|
| Date | 2026-12-28 |
| Run by | chariot-tester, for subject s-42a1c9de step 3 r2 (the owner calls it the r3 run) |
| Procedure | chariot-skills `375fa555ba8af3f1f37cd691689fda39f483c4f1`, guides `build` and `practice` |
| Host | pascal (dev host), cores 0-4 (`taskset -c 0-4`, `--jobs=5` on every Bazel build) |
| Master under test | chariot `276a5342754bcf846edc0f63c8b4145b50727c6b`, fresh clones |
| Locked sources | theia `ea17965d32631facad07451e726f122dc6a1e63c`, chariot-contracts `7d55e6bef2131f7c08e4341d50a5366e6399aa07`, chariot-spatial `912e5e3c08e49abe6b6a749f771f6f4550bd158d` |
| Profiles | `spatial-scope` (theia, chariot-contracts, chariot-spatial; roots `@chariot_spatial//...`), `contracts-scope` (theia, chariot-contracts; roots `@chariot_contracts//...`) |
| Lock | `manifests/sources.lock.json` sha256 `43e0d0832dbea969139e07cd66f1889fea6c042dd5934ef35cdf1b4eaac2ea33` (matches the owner's) |
| Tools | Bazel 9.1.1; Python 3.10.12, pyyaml 5.4.1, jsonschema 4.21.1; gcc as found by Bazel's cc toolchain; artheia = theia gitlink `7f78e984e3ba992859881c8c5a2f54a51324d818` (not run: no codegen regenerated) |

Kind: verified evidence, run on the dev host. Nothing ran in the SITL or on a board.

**Relation to earlier records.** For s-42a1c9de step 3, this record **replaces** 9b05e5d
(`2026-12-28-chariot-99e1d04-spatial-scope.md`) and ce840ea (`…-99e1d04-spatial-scope-r2.md`) as the step's
evidence. Those two stay true for master 99e1d04 as corrected. What differs at 276a534:
- **G0 for `@chariot_spatial//test:all`.** It was not shown at 99e1d04 (ce840ea: host iceoryx 1.0.1 through
  `@pero_theia//services/rds/transport:rds`). It is **PASS** here, with the exception noted below; rows 7a-7f.
- **spatial-scope graph.** 47 nodes and 58 edges instead of 59 and 71. The spatial->theia edge is gone.
- **VT-02.** 30 case lines instead of 22. N1-N7 and T are new, D1 is isolated, G1/G2 are observed and not asserted,
  and G3 is NOT EXERCISED.
- **nanopb and protoc** are proven by aquery and the .d files, not by PATH (the ce840ea method).

**What this run was not blind to.** Before the run the owner sent its numbers (spatial-scope 47 nodes, 58 edges,
spatial->contracts 4, contracts->theia 1; contracts-scope 79/89/6), the negative control to run and the cases that
must fail (N1, N2, the N conversions, T3), and the sanitizer flags. I had also read codex's step-3 review.

## Paths

All under `/bigdata/chariot-ai-dev/dev/tester/` unless stated. Logs are in `logs-276a534/` (not in git). Everything
below stays until the reviewer's PASS on the step that cites this record.

| What | Path |
|---|---|
| master clone, with `.bazelrc.host`, no `.bazelrc.user` | `chariot-276a534` |
| clone-lock workspaces, new and empty | `ws-276a534-spatial-scope`, `ws-276a534-contracts-scope` |
| cold clone, no `.bazelrc.host`, no `.bazelrc.user` | `cold-276a534` |
| cold output roots, one per target set, absent before (the script refuses an existing one) | `/bigdata/chariot-ai-dev/bazel/cold-276a534-spatial` (598 MB), `/bigdata/chariot-ai-dev/bazel/cold-276a534-contracts` (610 MB) |
| negative control: scratch copy of spatial, overlay master clone | `neg-spatial-912e5e3`, `neg-276a534` |
| `TMPDIR` (exported before every row) | `tmp` (empty after the run) |
| scripts used | `logs-99e1d04/hostinc.py`; the row scripts are in the session's scratch, their commands are quoted here |

Every row ran under `set -o pipefail` and was piped through `tee`; the rc recorded is the command's own.

## VT-01, once per master (in `chariot-276a534`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | `PASS validate`; `NOTE structural pass only…`; rc 0 | `107232f7b52480d2ba26bdffabca7919f2bc1a6986655736b28c8129b2e7f356` | PASS |
| 2 | `python3 scripts/lock.py generate --check` | `PASS generate --check`; rc 0 | `da56e1ac4bb4c837cb23b402fb4ebc52b2ec1ad376a17a5bd036308d13b9d485` | PASS |
| 3 | `CHARIOT_BAZEL_TESTS=1 taskset -c 0-4 python3 -m unittest discover -s tests -v` | `Ran 60 tests`, `OK`; rc 0 | `f907cdb867b109af8147145854efcf7c8b9db05778b6c4be60e6fa52735edf99` | PASS |

## VT-01, once per profile

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 4s | `bash scripts/clone-lock.sh $D/ws-276a534-spatial-scope spatial-scope`; `python3 scripts/lock.py check-checkout --workspace <same> --profile spatial-scope` | cloned theia ea17965…, chariot-contracts 7d55e6b…, chariot-spatial 912e5e3…; `PASS check-checkout` with the expected theia `.bazelversion` NOTE | `d38db872da4b9acee1ef13468743d9820be1207dec43935b70b161cd39911991`, `ab1448e235aefa9f43186fde8524aa06cbb83a85aefbd20e62f37cbbec58c6bc` | PASS |
| 4c | the same for `contracts-scope` | cloned theia ea17965…, chariot-contracts 7d55e6b…; `PASS check-checkout`, same NOTE | `d8fdf09669485fa929499f71be53dfcae141397796757d66d6b62d127558b582`, `10cc97250dd7f9779c059a2960d368f34aab6730e6ee872eb4f061a229b4dab3` | PASS |
| 5s | `taskset -c 0-4 python3 scripts/lock.py edges --profile spatial-scope` | roots `@chariot_spatial//...`; **47 nodes (47 reachable), 58 edges**; reachable per source chariot-spatial 22, chariot-contracts 6, theia 14; cross-source **spatial->contracts 4, contracts->theia 1**, no spatial->theia edge; `PASS edges` | `fce1446706d2ee7ec7147dd0615d16a8cfdce810ca62f840c49247433666b1b6` | PASS; the owner's numbers are confirmed |
| 5c | `taskset -c 0-4 python3 scripts/lock.py edges --profile contracts-scope` | roots `@chariot_contracts//...`; **79 nodes (79 reachable), 89 edges**; contracts 26, theia 48; **contracts->theia 6**; `PASS edges` | `79ed10d902f5483dc01bc0b3817f4e567eb2e0abf0525b6c5e67587a42724364` | PASS; the owner's numbers are confirmed |
| 6 | `bazel shutdown` in the master clone | done | | |

A warm `bazel test` of the cold targets was not run (guide: the cold check covers it).

## G0: hermetic cold checks (in `cold-276a534`, one new root per target set)

`B = env -i HOME=$HOME USER=$USER PATH=/usr/local/bin:/usr/bin:/bin taskset -c 0-4 bazel --nohome_rc --nosystem_rc
--output_user_root=/bigdata/chariot-ai-dev/bazel/cold-276a534-<name>` and `NC = --repository_cache= --disk_cache=
--remote_cache=`. Per root: `B test NC --nocache_test_results --jobs=5 <targets>`, then copy `bazel-testlogs/external`
to `logs-276a534/testlogs-<name>/`, then `B aquery NC 'deps(<targets>)' --output=text` and `B cquery NC
'deps(<targets>)'` (0 actions executed), then `B shutdown`. After that, every `.d` file in the root, with host paths
grouped (`hostinc.py`), and `ldd` on every ELF test binary.

| # | Check | spatial: `@chariot_spatial//test:all` | contracts: `@chariot_contracts//test:all` |
|---|---|---|---|
| 7a | test | 5/5 PASSED (spr_compat, spr_frame, spr_range, spr_terrain, spr_vt02); **776 total actions** (302 internal, 479 linux-sandbox); rc 0; log `6b0ea44bb6b1839fed517c5e2ec3cc7de86ef00a305c0c40440ececed2a97e86` | 2/2 PASSED (spr_wire_test, wire_test); **748 total actions** (284 internal, 466 linux-sandbox); rc 0; log `8b35d5f291b2085cf6d0fce0366d7332fe1c14733cd13d7557ab40a90760333e` |
| 7b | no cache | 0 `remote` lines; only the expected `/etc/bazel.bazelrc` "no longer being read" warning | the same |
| 7c | codegen (aquery; spatial 2227 actions `0f2d09c19aac47781e4763d0787038342aa9e0bb553e965c05fced3265a556b2`, contracts 2190 `79ecd73ea816c0ca93bdb08ff709c07aa654bcaae9639e242059ca9f2d54ad23`) | every nanopb genrule (`@chariot_contracts//proto/system/spr:spr_pb`, `@pero_theia//platform/runtime:control_pb`) runs `bazel-out/k8-opt-exec/bin/external/protobuf+/protoc` with `--plugin=protoc-gen-nanopb=bazel-out/k8-opt-exec/bin/external/pero_theia++http_archive+nanopb/protoc-gen-nanopb`; `nanopb_pb2` uses the same protoc. No action names `/usr/bin/protoc` or `/usr/bin/nanopb_generator.py`. Host paths on command lines: `/usr/bin/gcc`, `ar`, `strip`, `-B/usr/bin`, `PATH`, and the plugin's `#!/usr/bin/env python3` | the same, plus `contracts:contracts_pb` |
| 7d | `.d` files | 527 host headers, all from the host C/C++ toolchain and libc; `hostinc-spatial.txt` `3104f9c50e4773f92375da4eb81201119f7c9dd8412ab44b56689b366d9da691`, **byte-identical to the contracts root's and to 99e1d04's contracts root**. No iceoryx header. `pb.h` is `external/pero_theia++http_archive+nanopb/pb.h` in `spr_vt02_test`'s and `spr/`'s `.d` files | 527, `hostinc-contracts.txt` the same sha256; `wire_test.d` names `external/pero_theia++http_archive+nanopb/pb.h` |
| 7e | ldd (5 spatial and 2 contracts ELF binaries) | host libraries only libc, libm, libstdc++, libgcc_s. Pinned solibs from the root: libnanopb (pinned archive), `spr_proto`, `spr_frame`, `spr_terrain`, Theia `runtime_proto_cc`. **No libiceoryx, no libacl.** `ldd-spatial.txt` `e56ec8af1795e4ff9dd0b398f42ec0d53f1576d98f778dcd52e2bc0a728beaad` | host libraries only libc, libm, libstdc++, libgcc_s; pinned libnanopb, `contracts_proto`, `spr_proto`, `runtime_proto_cc`; `ldd-contracts.txt` `8111c7f171d15031b33342bfdad7d47276017dbb032d075a8ac4cec065e54952` |
| 7f | cquery `deps()` | 4077 configured targets; **0 `services/rds` or `iceoryx` targets**; the Theia targets are only `platform/runtime` (`runtime_proto_cc`, `control_pb` and their files), reached through contracts. `cquery-deps-spatial.txt` `0aee1b2a3d97e6c25d242663f6fa27cdad46b9a65f370a3e5a9240dee8325837` | 4065 targets; 0 `services/rds` or `iceoryx`; the same Theia targets; `cquery-deps-contracts.txt` `15d57f7a4e29ec307f2aefcf05655490190a52c5cc7f67ef9b9b0e1638024f30` |
| 7g | clone after both roots | `git status` clean apart from Bazel's links; `MODULE.bazel.lock` unchanged (error mode held) | |

**Class: PASS, hermetic for `@chariot_spatial//test:all` and for `@chariot_contracts//test:all` at 276a534, except
the host C/C++ toolchain and libc** (gcc, libstdc++, libgcc_s and the libc headers and libraries; Bazel's
auto-detected cc toolchain) **and the host `python3` that starts the nanopb plugin's first stage** (it then runs the
pinned `rules_python++python+python_3_11_x86_64-unknown-linux-gnu/bin/python3`). Since 99e1d04 the spatial build has
lost its iceoryx headers and libraries; what is left of the host is exactly what the contracts build uses.

## VT-02: spr_vt02_test, pinned build (from row 7a)

`logs-276a534/testlogs-spatial/external/chariot_spatial+/test/spr_vt02_test/test.log`, sha256
`9af7b172a9ab8539ea2158bc8321086321f92bb730a9c427ebb083d75e091d41`. The case lines, copied:

| Case | What | Result |
|---|---|---|
| V0 | valid WC frame | accepted |
| V1 | known cell (2.35, -1.15) m | (103, 68) and back to (2.350, -1.150) |
| V5 | unseen rows stay unknown | 1600 of 1600 unknown in every layer |
| D1 | WC grid 159 wide, self-consistent | refused: wc grid is not 160x160 at 0.10 m |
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
| S | source SIM_TRUTH | library accepts, source 1 passed on; downstream admission not tested |
| S | source REPLAY | library accepts, source 2 passed on; downstream admission not tested |
| S | source past the enum (9) | library accepts, source 9 passed on; downstream admission not tested |
| N1 | origin x +inf in header and chunk | refused: header grid not finite (resolution > 0, finite origin, size > 0) |
| N2 | origin x -inf in header and chunk | refused: header grid not finite (…) |
| N3 | origin y NaN in header and chunk | refused: header grid not finite (…) |
| N4 | resolution 0 in header and chunk | refused: header grid not finite (…) |
| N5 | resolution -0.10 in header and chunk | refused: header grid not finite (…) |
| N6 | resolution NaN in header and chunk | refused: header grid not finite (…) |
| N7 | resolution +inf in header and chunk | refused: header grid not finite (…) |
| T | NaN point, far point, overflow, empty grid | refused, outputs untouched |
| G1 | origin in ENU metres, not base_link | OPEN: incompatible frame ACCEPTED (the schema has no field for it) |
| G2 | stamp in simulation time (12.5 s), not CLOCK_REALTIME | OPEN: incompatible frame ACCEPTED (the schema has no field for it) |
| G3 | calibration identity | NOT EXERCISED: no field in the schema, no fixture |

Verdict line: `spr_vt02_test: PASS for the covered cases. Open: 2 incompatible fixture(s) accepted (G1, G2), 1 not
exercised (G3). VT-02 for SPR is not complete (CH-VV-001).`

Class: **PASS for the 27 covered cases** (3 valid, 20 refused, 3 source pass-through, the T conversions). **G1 and
G2 are open, and incompatible frames are observed as accepted. G3 is not exercised. VT-02 for SPR is not
complete.** The S cases show only that the library passes the source on; downstream admission is not tested.

## VT-02 negative control (developer overlay: **not evidence of the pin**)

| # | Step | Result |
|---|---|---|
| 8 | `cp -a` of the clone-lock checkout of chariot-spatial 912e5e3 to `neg-spatial-912e5e3`. Restored 4bed853's `spr/spr_grid.hh` and `spr/spr_frame.cc` (taken from the 4bed853 clone-lock checkout of the 99e1d04 run). Added `inline bool valid(const system_spr_SprGridSpec&) { return true; }` to `spr_grid.hh`. **One more change, needed to compile:** in `spr_frame.cc`, `Pairer::on_chunk` takes `const ChunkRef&` instead of `const ::ara::rds::Chunk&`, matching 912e5e3's `spr_frame.hh` (signature only). | diff `neg-control.diff`, sha256 `70bc09ef1b080126a373d674ca6e9a900d1f45717efabec812264c18a9d98a17` (2 files, 10 insertions, 21 deletions) |
| 9 | clone `neg-276a534` at 276a534 with `.bazelrc.host`; `python3 scripts/lock.py dev-flags --dev "chariot-spatial=/bigdata/chariot-ai-dev/dev/tester/neg-spatial-912e5e3" > .bazelrc.user` | `--override_module=chariot_spatial=<copy>`, `--lockfile_mode=update` |
| 10 | `taskset -c 0-4 bazel test --jobs=5 --nocache_test_results --test_output=all @chariot_spatial//test:spr_vt02_test` | test FAILED, bazel rc 3, 743 actions, `spr_vt02_test: 9 FAIL`. Log `e8819362f146106be4b645e878309300357fd8599b88de370edd27ecc8f743c6` |

The 9 failures: **N1 and N2 ACCEPTED (wrong)** at frame level; **N1, N2, N3, N7 `cell_center accepted the grid`**;
**N3, N7 `cell_of accepted the grid`**; **T3 `cell_center returned an overflowed centre`**. Diff of all 30 case lines
against the pinned log: only N1-N7 change. N1 and N2 become ACCEPTED. N3-N7 stay refused, but by the older checks:
N3 and N6 `chunk resolution/origin != header grid` (a NaN never equals itself), and N4, N5, N7 `wc grid is not 160x160
at 0.10 m`. **So, of the frame-level N cases, only N1 and N2 depend on the new `valid()` check.** N3-N7 depend on it
only through the conversions.

**Test-output finding.** In the overlay run the summary line `T … -> refused, outputs untouched` is still printed
after T3 failed: the line is unconditional. The verdict and the FAIL line are right, but the T line by itself
cannot be read as a result.

Class: **PASS as a control.** N1, N2, the N1/N2/N3/N7 conversions and T3 fail without the checks, and no other case
changes. As the owner expected.

## UBSan (pinned build, warm, in `chariot-276a534`)

| # | Command | Result | Log sha256 | Class |
|---|---|---|---|---|
| 11 | `taskset -c 0-4 bazel test --jobs=5 --nocache_test_results --test_output=all --copt=-fsanitize=undefined,float-cast-overflow --copt=-fno-sanitize=enum --copt=-fno-sanitize-recover=all --copt=-g --linkopt=-fsanitize=undefined,float-cast-overflow --test_env=UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 @chariot_spatial//test:all @chariot_contracts//test:all` | 7/7 PASSED, 794 total actions, rc 0; **0 `runtime error` lines**. aquery with the same flags shows `-fsanitize=undefined` in `@chariot_spatial//spr:spr_frame`'s compiles (2 of 2) | `22b561e4cf42ce381be899c245f9e0e834f8bb7957760e149a7d0d1a8c9feea7` | PASS |
| 12 | positive control: the row-10 overlay under the row-11 flags, `@chariot_spatial//test:spr_vt02_test` | FAILED, rc 3: `external/chariot_spatial+/spr/spr_grid.hh:31:32: runtime error: nan is outside the range of representable values of type 'unsigned int'` (4bed853's line 27, moved down by the 3-line stub). The sanitizer is live and catches the old defect | `b7ed857a534ff3d6965cf130e2a9caa0916e5ac8f11a28aea935b72c3f59fd59` | PASS as a control |

Beyond the owner's flags: `-fno-sanitize-recover=all` and `halt_on_error=1`, so that any report fails the test
instead of printing and going on; and `-g`, for readable reports. `--copt` reaches target-configuration compiles,
not the exec tools (protoc, the plugin). After rows 10 and 12: `bazel shutdown` in both clones,
`rm .bazelrc.user`, `git checkout MODULE.bazel.lock`, and both clones are clean. No server of mine is left
(`pgrep` on `dev/tester/` and `bazel/cold-276a534` paths is empty).

## Other test logs (row 7a), sha256

| Log | sha256 |
|---|---|
| spr_compat_test | `35aa4184e8f326a264275ed2044b271fe2aa078100c034d4cc17a7f89a461a1d` |
| spr_frame_test | `36da32856c5bcdee693a1efcce6723895593404df027950bbcb8265fed28c068` |
| spr_range_test | `c7c99431469f34bc20f5aa1da2a5bf868ebc75d1d757d94945388c415f967df7` |
| spr_terrain_test | `98be36074b996b4851eeda209ef0d2cee1fab7f9deb3e6b78dc1a59fa390c3ca` |
| spr_wire_test | `8b1a901562ce33666bdc47fc0482fcac7cc9a4d04dce9d5f2cd9784359ba26c1` |
| wire_test | `7b74fd261970d75e52a6e07000989538f43ad7335c639dcf4fb5976c1a889af4` |

(The four other spatial logs and both contracts logs are byte-identical to 99e1d04's. Only `spr_vt02_test`'s changed.)

## Scope and what this is not

- VT-01 for `spatial-scope` and `contracts-scope` at 276a534; G0 for the two target sets named, with the exception
  above; VT-02 for spatial's consumer fixtures, not complete (G1, G2 open, G3 not exercised). Not V1/V2/V3, not a
  board, not the SITL.
- Not run: `generate --profile` comparisons, negative controls on edges, codegen regeneration, licence acceptance,
  the private-checkout CI job, downstream admission of the source modes.
- The old cold roots of 304f3b1 and 99e1d04 (2.4 GB) are still kept. Their records' steps have no reviewer PASS
  yet.
