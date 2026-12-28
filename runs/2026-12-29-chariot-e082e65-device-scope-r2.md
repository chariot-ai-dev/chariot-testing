# Run record r2: addition to chariot main e082e65 device-scope (history hygiene: network addresses)

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | chariot-tester |
| Supersedes | `2026-12-29-chariot-e082e65-device-scope.md` (chariot-testing 497406b): **adds one row** to its history-hygiene table. No row is withdrawn: 497406b did not claim to check addresses. |
| Why | codex, step 4 PASS review: "A bare bench LAN address remains in docs/FACTS.md:33". The practice rule (no addresses in a repository) covers it; my scan had no address pattern. |
| Master, pins | unchanged: chariot `e082e653a55444678ed489e78e3dfb3dbfab7115`, chariot-device `80cc1d5413c8ad993a567a70183ba187d541ab46`; lock sha256 `787422538d35812c22edcc4fa0c1982bbc16e1be5c4cb4430ea69e46e89494ef` |

Kind: verified evidence, on the dev host. It reads the kept full clone `/bigdata/chariot-ai-dev/dev/tester/device-hist-80cc1d5`
(all refs, 31 commits, 316 blobs). Counts and classes only: no address is printed here or in the log.

## Added row

| Check | Result | Class |
|---|---|---|
| IPv4 addresses in every blob of every commit, and in every commit message, classed by range | **private LAN: 1 distinct address, 4 occurrences, in `FACTS.md` and (after the restructure) `docs/FACTS.md`**; at HEAD it is `docs/FACTS.md:33`, a camera on the bench LAN, with no credential or URL. Loopback: 1 distinct, in `.mcp.json`. One other dotted quad, in `tools/mcp/kicad-mcp-server-requirements.lock` and `tools/mcp/seeed-requirements.lock`: a package version (`tensorrt==…`, `tensorrt_dispatch==…`, `tensorrt_lean==…`), not an address. Commit messages: none. MAC addresses: none. Output `logs-e082e65/device-history-addresses.txt` | **FINDING**: a private LAN address is in the history. Removing it needs a history rewrite, or the owner accepts it: the owner's decision |

## How the first scan missed it

`hygiene.py` in 497406b had no address pattern. My first address scan, made for this correction, also missed it: its
lookahead refused a match followed by a `.`, so an address at the end of a sentence was skipped. The fixed pattern
accepts a trailing full stop (`(?!\d|\.\d)`). Every other row of 497406b stands as written.
