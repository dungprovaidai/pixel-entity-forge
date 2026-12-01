# Package verification v2.0

Environment: Python 3.13.5 with Pillow 12.3.0 in the creation runtime (not the owner VPS). All bundled samples are original code-authored assets; no external repository or paid media API was executed for v2.

## Observed checks

- PASS: v1 compatibility suite (5/5); v2 suite (8/8). Together 13 tests, including deliberate invalid input, missing required action, invalid impact event, layer recomposition mismatch, bad source hash, off-canvas patch, invalid palette key and coordinate tests.
- PASS: the new rig rendered and validated 2,232 frames across the 3 reference configurations with each of 6 equipment choices, 6 actions and 4 directions. No canvas border contact; premultiplied RGBA recomposition matches; named socket points are inside frames. This is a finite set of tested combinations, not exhaustive validation of every arbitrary config.
- PASS: v2 benchmark manifest includes 9 new/redesigned example assets, 77 animation sheets, 408 frame rectangles (372 humanoid, 36 creatures). Exported knight layers are additional aligned layer sheets, not extra animation clips. Zero technical errors; 47 warnings solely about repeated frame poses/holds, not clipping. The old benchmark of 13 assets / 10 animation sheets / 62 frames is retained separately.
- PASS: regenerated v2 benchmark in a separate temporary directory and compared exact file bytes against all regenerated shipped benchmark outputs in this runtime; no mismatches. Other Pillow versions may encode PNG/GIF differently.
- PASS: executed example pixel patch and reference statistics CLI; verified before/after/change evidence and source hashing. Patch example changes a single native crown highlight to demonstrate exact editing, not an automatic art-improvement algorithm.
- Visual review (self-review): inspected actual character rest directions, v2 contact sheet, comparison with v1, and east attack filmstrip. Improved character identity, equipment visibility, primary shapes and distinct weapon tiers. Corrected early canvas border contact, a variable blade reach defect and insufficient idle pose differentiation. The compact attack arc still has limited reach; the humanoid proportions remain deliberately stylized, and complex actions need more room and bespoke art. No independent visual reviewer or live-game playback verification was available.
- NOT VERIFIED: OpenCode discovery/execution on the owner's VPS, engine importer/gameplay integration, impact event/hitbox semantics, live visual playback quality, full four-direction creature animations, A/B model effectiveness, all user-defined part combinations. West mirrors east lighting/asymmetry. New creature examples cover only their listed profile clips. Reference stats and review boards are objective evidence, not learned style or artistic scoring.

Run `python scripts/selftest.py` and `python scripts/selftest_v2.py`. For production, repeat the audit, inspect playback and actual game backgrounds with the project art bible, and run runtime integration tests. No pass is an artistic guarantee.

---

## Retained v1 verification record

Environment: Python 3.13.5 with Pillow 12.3.0 in the creation runtime. Bundled examples are original code-authored samples, including the earlier original scavenger and dragon reference designs. No third-party artwork or API-generated imagery is bundled.

- PASS: generated 13 benchmark designs, 10 animation sheets and 62 frame rectangles; manifest audit returned no errors or border-touch warnings after repair. Repeated key poses are reported as warnings (not 62 distinct poses). Counts: 3 humanoids, 3 small monsters, 1 boss, 6 equipment icons.
- PASS: rendered a separate declarative 24x24 gemblade recipe, audited it, and tested a synthetic layered two-frame animated recipe.
- PASS: five self-tests, including exact deterministic regeneration in the tested runtime, strict coordinate/palette checks and negative fixtures (overlap, invalid dimensions/anchor, escaping source path, off-palette/nonbinary alpha). Pillow versions may produce different encoded bytes; inspect visual equivalence and regenerate benchmarks deliberately if changing runtime versions.
- Visual: inspected enlarged contact sheets, clarified sword versus dagger silhouettes, repaired padding. Character silhouettes, distinct creature forms and materials are readable on the neutral preview. The benchmarks are deliberately simple; several idle frames repeat and equipment icon art is not a complete held-item system. Full in-context/dark-ground review and animation playback review remain pending.
- NOT VERIFIED: OpenCode session discovery/execution on the user's VPS, target game engine integration, complete 4-direction production animation matrix, combat events, per-game hand/grip sockets and hitboxes. The reference JS is an earlier architecture example, not newly verified in this package. No external repository was installed.

Run `python scripts/selftest.py` from the skill or by absolute path to verify the local Python baseline. Technical pass is not artistic certification.
