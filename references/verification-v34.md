# v3.4 verification

## Scope
Update to the complete v3.3 skill archive. Change the default `handcraft_lab.py` downward-slash poses, add a drop phase for both sword and greatsword, lower the follow/hold poses and defer lift to recovery. Preserve all older tools and asset examples. Use Python/Pillow on the original native 80x72 action frames with anchor (36,48), same actor design, palette and weapon geometry. No image-generation service or FX used.

## Reproduced bug and repair
The original v3.3 greatsword main hand y values are 35 (strike), 36 (follow), 35 (brace); the off hand is 36, 34, 33. In v3.4 those values are 35, 42, 43 and 36, 41, 43 respectively, with a new intermediate drop frame. The sword main hand goes from 35 to 42 at follow and remains 42 at settle. Both weapons now visibly lower their arms and hold low before recovering. Long blades use shallower angles in the low finish to avoid crossing the floor. New pose geometry preserves the original projected grip/cuff/visor/guard checks.

## Test evidence
Run `python -m unittest discover -s scripts -p 'selftest*.py' -v` from the skill directory. Observed 44/44 tests pass (37 prior tests plus 7 new regressions). New tests verify both repaired clips, reject the real v3.3 pose sequences even though their individual grip checks pass, reject a high heavy brace, delayed hand descent and insufficient low hold, verify frame duration/event metadata and confirm invalid legacy export does not publish a sheet. Both new assets pass `audit.py`; duplicate ready-return frames are intentional. New frames: 11 sword + 12 greatsword, including ready return frames. The report in each export records the evaluated grip and elbow trajectory.

## Review and limitations
Inspected actual comparison images and the full greatsword filmstrip on a fixed ground plane. The low finish now reads more clearly without FX. The blade is nearly horizontal in the low brace because of floor clearance, and the armor/body still has a stylized rigid appearance; do not interpret this repair as finished professional animation. Only east-facing grounded profile sword and greatsword were repaired and verified. The new gates are benchmark-specific, not universal anatomy. The GIFs were exported from actual frames; continuous playback and in-game integration were not independently verified. No OpenCode VPS or game-engine test. Keep the legacy four-direction rigs available but do not silently claim their animations received this fix.
