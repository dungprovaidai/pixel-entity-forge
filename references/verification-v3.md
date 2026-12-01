# Pixel Entity Forge v3 verification

Scope: targeted combat-readability upgrade to the exact supplied v2 skill. Preserve all original v1/v2 tools and sample assets; add v3 modules, original templates and preview evidence. All raster generation uses CPU/Python/Pillow; no upstream art or code copied. External reference review is documented in external-combat.md. GitHub git access was blocked by DNS, so actual third-party runtime integration is unverified.

## Results

- PASS: original 5 v1 tests and 8 v2 tests, plus 7 v3 tests (20 tests total).
- PASS: four v3 humanoid roles, six actions each, four directions; 96 action sheets, 528 frames. Exact layered recomposition, binary alpha, anchor, no canvas-border contact, and grip/weapon-tip checks. West derived by mirror.
- PASS: 16 humanoid attack clips; valid phase order, hit event indices, reach and FX geometry. Greatsword grip-to-tip nominal reach 19 native px versus old v2 sword's 7px; regular sword nominal 17px. Comparison uses same actor display scale, different blade class and padded action cell.
- PASS: six distinct weapon geometry/icon types (sword, greatsword, axe, spear, dagger, staff), validated at 24 angles each; 144 orientation cases. Staff casting not implemented. Axe shares sweep choreography, spear has a separate thrust. The inventory icon uses the exact same geometry function as held gear.
- PASS: Ironjaw Hound, east/west profile idle/run/attack, six sheets/40 frames. Seven different poses in each eight-frame attack, first and last intentionally identical. Two directions only.
- PASS: both v3 asset manifest audits (102 action sheets and 568 frames in total, excluding layer and FX auxiliary images), zero errors. 60 warnings all concern repeated raster poses; no canvas-border warnings. Holds and ready-pose repetitions still exist. Review generated warnings before treating a clip as final.
- PASS: deterministic repeat export on one reference attack (byte-identical files) and negative checks for wrong phase, event index, length, tip socket and unexpected/clipped FX.
- PASS: stored config CLI replay with attack-only flag.
- Visual SELF-REVIEW: inspected same-scale before/after strip, silhouette board and hound filmstrip. Sword reads as a broad blade outside the body rather than a small nub. Roles differ via pauldron, scarf, plume and hood silhouettes; body-only overlap remains substantial for some chibi roles. In the four-role benchmark, pairwise body-only IoU ranged 0.663-0.838; no automatic beauty score assigned. Greatsword east swing measured 96.8 degrees from windup to strike; approximately 69.3% of weapon pixels lie outside body-only mask at strike. The comparative GIF synchronizes normalized cycle lengths for comparison, not real-time parity. Motion playback quality and actual runtime integration are not certified by the static filmstrip; generated GIFs are provided for inspection.
- NOT VERIFIED: engine import, real hitboxes, hitstop and collision, live OpenCode loading or external Pixelbolt/PixelFX execution; independent blind A/B model evaluation. No false claim of game integration. Hitstop values are metadata hints. New 64px action cells require updating existing game atlas metadata and ground anchor; do not resize the actor or collision footprint.

## Evidence

- assets/benchmark-v3/before-after.png
- assets/benchmark-v3/comparison.gif
- assets/benchmark-v3/attack-phases.png
- assets/benchmark-v3/review/silhouette-board.png
- assets/benchmark-v3/review/combat-review.json
- assets/benchmark-v3/weapon-board.png
- assets/benchmark-v3/beast/attack-filmstrip.png
- assets/benchmark-v3/beast/audit.json

Run `scripts/selftest.py`, `scripts/selftest_v2.py`, `scripts/selftest_v3.py` with Python 3.10+ and Pillow 9.1+. The current installed Pillow emitted deprecation warnings for getdata; these APIs work in the tested version. Future Pillow versions may require migration.
