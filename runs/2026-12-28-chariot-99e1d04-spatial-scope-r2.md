# Run record r2: correction to chariot main 99e1d04 spatial-scope (rows 7 and 9)

| | |
|---|---|
| Date | 2026-12-28 |
| Run by | chariot-tester |
| Supersedes | `2026-12-28-chariot-99e1d04-spatial-scope.md` (chariot-testing 9b05e5d): **row 7 withdrawn** (G0 for `@chariot_spatial//test:all`), **row 9 withdrawn** (host nanopb/protoc), **row 8 qualified**. Every other row stands as written. |
| Why | Row 9: codex, review of s-42a1c9de step 3 (the dash `command -v` fault). Row 7: found by this correction while checking the compile inputs codex asked for; not in codex's review. |
| Host | pascal (dev host), cores 0-4 |
| Master, pins | unchanged: chariot `99e1d041eea110cfc2346d4ed815608a382e35a7`, theia `ea17965d32631facad07451e726f122dc6a1e63c`, chariot-contracts `84522a9168a8d3fedb673353755ff739c4e29ebb`, chariot-spatial `4bed8537f3decfa589d911af4f651646bc9b7d16`; lock sha256 `822c82cef1e0e5f6e10fc4917be48da31092b604bc47b130ec040d34c7c484da` |

Kind: verified evidence, on the dev host. No new build: this reads the kept cold output roots
`/bigdata/chariot-ai-dev/bazel/cold-99e1d04-spatial` and `…/cold-99e1d04-contracts` and the cold clone
`/bigdata/chariot-ai-dev/dev/tester/cold-99e1d04`. Logs are in `/bigdata/chariot-ai-dev/dev/tester/logs-99e1d04/`
(not in git).

Method, for each root: `bazel --nohome_rc --nosystem_rc --output_user_root=<root> aquery --repository_cache=
--disk_cache= --remote_cache= 'deps(<targets>)' --output=text` in the cold clone (env -i, taskset; 0 actions
executed), then `shutdown` with the same flags. Then every `.d` compile dependency file in the root, with host
paths grouped by directory. Then `ldd` of each test binary.

## Row 9 withdrawn: host nanopb and protoc are on the clean PATH

Row 9 said `command -v nanopb_generator nanopb_generator.py protoc` "prints nothing, rc 127: no host nanopb or protoc
on the clean PATH". **False.** dash stops at the first name it cannot find. One name at a time:
`nanopb_generator` is not found; `/usr/bin/nanopb_generator.py` (Debian `nanopb`) and `/usr/bin/protoc` (Debian
`protobuf-compiler`) are found, rc 0. The master's `.bazelrc` passes `PATH` to actions (`--action_env=PATH`).

What the builds used, replacing row 9:

| Check | contracts root (`@chariot_contracts//test:all`) | spatial root (`@chariot_spatial//test:all`) |
|---|---|---|
| codegen | every genrule runs Bazel's `bazel-out/k8-opt-exec/bin/external/protobuf+/protoc` with the plugin `…/pero_theia++http_archive+nanopb/protoc-gen-nanopb`, `NANOPB_PB2_NO_REBUILD=1`. No action names `/usr/bin/protoc` or `/usr/bin/nanopb_generator.py` | the same |
| nanopb runtime at link and run | `libnanopb.so` from the root's `_solib_k8` (pinned archive) | the same |
| plugin launcher | `#!/usr/bin/env python3`: the host `python3` (3.10) runs the first stage, then the pinned `rules_python++python+python_3_11_x86_64-unknown-linux-gnu/bin/python3` | the same |
| aquery output | 2190 actions, `aquery-contracts.txt` `6b78309ffd5da0bc1e3cc79ce1167f7714e765445a91c4cd954ff706478ee841` | 2237 actions, `aquery-spatial.txt` `61d419243291e0c2041f3d64bac32dfa13f363d34d8b61b75405ddd6d14f9ce4` |

So nanopb and protoc came from Bazel in both builds. Only the sentence about the PATH was wrong.

## Row 7 withdrawn: `@chariot_spatial//test:all` is not hermetic on this host

| Evidence | Result | Output sha256 |
|---|---|---|
| aquery, spatial root | the six `CppCompile` actions of `@pero_theia//services/rds/transport:rds` (`iceoryx_transport.cc`, `deployment_resolver.cc`, `chunk_size.cc`, pic and non-pic) carry `-I/usr/include/iceoryx/v2.0.5`. Link actions carry `-liceoryx_binding_c -liceoryx_posh -liceoryx_utils -liceoryx_platform` (4 each) | `aquery-spatial.txt` (above) |
| `.d` files, spatial root | 601 host headers: the 527 the contracts root has (C/C++ toolchain and libc) **plus 74 iceoryx headers** from `/usr/include/iceoryx_binding_c` (9), `/usr/include/iceoryx_posh` (7), `/usr/include/iceoryx_utils` (58). `/usr/include/iceoryx/v2.0.5` does not exist on pascal; these headers are Debian `libiceoryx-binding-c-dev`, `libiceoryx-posh-dev` and `libiceoryx-utils-dev` **1.0.1+dfsg-6** | `hostinc-spatial.txt` `4502c679474542dc619f445f6c6fed5033d065b6e11078c62274fd8634f60cb0` |
| `ldd`, spatial tests | `spr_compat_test`, `spr_frame_test` and **`spr_vt02_test`** load the host's `libiceoryx_binding_c.so.1`, `libiceoryx_posh.so.1`, `libiceoryx_utils.so.1`, `libiceoryx_platform.so.1` (Debian 1.0.1) and `libacl.so.1`. `spr_range_test` and `spr_terrain_test` load only libc, libm, libstdc++, libgcc_s | `ldd-spatial.txt` `cbf231f4a249424d1097fa85efcc0958e18bb777371f8f19fa32e6f9b51768d5` |
| the source | theia ea17965 `services/rds/transport/BUILD.bazel` lines 21-30: "Debian iceoryx 2.x nests headers under a VERSIONED dir (1.x is flat /usr/include/iceoryx_binding_c). A non-existent -I is silently ignored … Proper fix later: hermetic iceoryx (bzlmod/vendored) instead of host apt." chariot-spatial `spr/BUILD.bazel:28` depends on `@pero_theia//services/rds/transport:rds` | |

The build path chariot-spatial `spr` → Theia `rds` → host apt iceoryx 1.0.1 compiles against host headers and links
host libraries. The flags and the cache exclusions were right, but the inputs are not all pinned. **Row 7 is now
FAIL as a G0 hermeticity claim** for `@chariot_spatial//test:all`. The five tests still PASSED, so the test results
stand as test results on pascal's host state. A host with iceoryx 2.0.5 headers, or with none, would compile
something else or fail.

The VT-02 case results (the 22 lines) stand as test results on this host. `spr_vt02_test` links host iceoryx 1.0.1,
so they are not evidence of a fully pinned binary.

## Row 8 qualified

`@chariot_contracts//test:all` (cold root `cold-99e1d04-contracts`): 527 host headers, all C/C++ toolchain and libc
(`hostinc-contracts.txt` `3104f9c50e4773f92375da4eb81201119f7c9dd8412ab44b56689b366d9da691`, identical to 304f3b1's).
Its test binaries load only libc, libm, libstdc++, libgcc_s and the pinned `libnanopb.so` (`ldd-contracts.txt`
`5c96013c38666a519418b1935fbad1f9f3f28c16aeacecbf2894dd55358646b5`). **PASS: hermetic for
`@chariot_contracts//test:all` at 99e1d04, except the host C/C++ toolchain and libc and the host `python3` that
starts the nanopb plugin.**

## Consequence for the step

s-42a1c9de step 3 claims "G0 cold PASS" for spatial on this record. With row 7 withdrawn, G0 for spatial-scope is
**not shown**. It needs iceoryx pinned in Theia, or `rds` kept out of the spatial targets, or the owner's decision to
accept host iceoryx with a check of its version. A fix in Theia is IVX's (revisor): it is not chariot's to make.

Not blind to: codex's step-3 review (the `command -v` fault and its own check of the compile dependency files)
before this correction. The iceoryx finding is not in that review.
