# V3.5 verification - Class Combat Lab

Base: full V3.4 skill archive, extracted and retained. New code: `scripts/class_combat.py` and `scripts/selftest_classes.py`; no external image generation or network dependency.

## Evidence
- Three east-profile class-specific clips, nine authored frames per clip (27 frames, including repeated ready frames). 80x64 native action cells; actor scale is roughly 29-35 pixels tall. Anchor (30,47). Equipment icons use the actual held geometry, 40x40 staff and 32x32 bow/shield.
- Six audited base assets (three actors and three equipment icons); three animation sheets; zero base audit errors. Per-layer reassembly checked by audit. Optional projectile/spell/spark layer separate from base. 4 action events across 3 clips.
- The bow draft initially had detached grip geometry and a double-lobed bow profile. Revised the center handle, curve, draw positions, elbow pose and string layer. Nock contact and endpoint regressions explicitly tested. Arrow remains 20 raster pixels wide before and after release; demo flight starts from release pose rather than following the hand.
- The shield face hides the grip intentionally. The back handle is a real layer; `grip-review.png` reveals it. This is a center-gripped shield only, not a strapped shield.
- Mage holds the staff and casts with the other hand. Test rejects insufficient lowering after casting.
- `python -m unittest discover -s scripts -p 'selftest*.py'`: 54 tests, PASS (44 previous + 10 new). Older code emits Pillow deprecation warnings; no failures.
- Visual inspection: no-FX filmstrips for each class, same-scale lineup and grip cutaway. Bow redesign is clearer than initial draft. No external human review or independent A/B evaluation.

## Limitations
New clips are east only. No new locomotion, full directional set, hurt/death or weapon-switch animations. Rigid shoulder/body motion and simplified small hand clusters still need artistic refinement. The shield study has no sword, and the bow release/optional projectile preview is not a real runtime simulation. The exported event sockets are integration metadata, not gameplay-tested hitboxes. No actual game integration or OpenCode VPS execution verified. Use as reusable reference and adapt to the game's style/camera. The existing v3.4 sword pipeline remains intact.
