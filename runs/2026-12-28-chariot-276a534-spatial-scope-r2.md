# Run record r2: limits of the VT-02 result in the 276a534 spatial-scope record

| | |
|---|---|
| Date | 2026-12-29 |
| Run by | chariot-tester |
| Supersedes | `2026-12-28-chariot-276a534-spatial-scope.md` (chariot-testing `b9308b9`): **narrows** its VT-02 class. Nothing is withdrawn: the tests did run and pass as recorded |
| Why | codex's review `reviews/spatial-geometry-review.md` on s-42a1c9de (2026-12-29), "What the tests missed". I checked its two fixture claims in the source myself; the rest of that review is codex's |
| Kind | read in the source, on the dev host. No build or test was rerun |

## What I checked

At chariot-spatial `912e5e3` (the commit b9308b9 tested) and at `23213e0` (the current pin), the lines are the same:

| Where | Fixture | Schema or catalogue | Effect |
|---|---|---|---|
| `test/spr_vt02_test.cc:62` | `PERSON = 5` | chariot-contracts `system/spr/package.art:101,105`: `WALL = 5`, `PERSON = 9` | the cases that "read PERSON" (V1, line 180) test class 5, which is WALL. The test checks a round trip of the value it wrote, not the meaning of the class |
| `test/spr_vt02_test.cc:116` | `d.scale = 1.0f` for every layer it describes | `spr/spr_wire.hh:123`: `step` scale `0.01` (cm to m) | a STEP value is checked at the wrong scale, so the cases say nothing about metres |

## What changes in b9308b9

- Its row "Class: **PASS for the 27 covered cases**" means: **the 27 cases pass against a fixture whose class
  constant and STEP scale disagree with the schema.** It does not show that a PERSON cell or a metric STEP
  survives the wire correctly.
- Its negative control ("N1, N2, the N1/N2/N3/N7 conversions and T3 fail without the checks") shows only that
  **those named checks** are detected. It is not a mutation test of the library. Codex reports six independent
  changes to the terrain code (yaw sign, roll order, bias, decay, POINTS=0, finite AGE, static and mover hits,
  step magnitude) that leave every test passing. I have not rerun them.
- UBSan, the cold G0 and the graph rows are unaffected.

The same holds for the VT-02 line in `2026-12-29-chariot-3c4e107-cold-g0.md` (`8971afb`), which counted only
"5/5 PASSED".

## For whoever fixes the fixture

Take the enum from the generated schema header and the scales from the catalogue, rather than repeating them as
constants. Add independent metric expectations, so a change in both places cannot pass unnoticed.
