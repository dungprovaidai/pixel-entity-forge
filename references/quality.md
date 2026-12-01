# Quality gates and art review

Technical pass, visual review, and engine integration are separate verdicts. Mark each PASS / FAIL / NOT VERIFIED. Do not merge critical failures or invent aesthetic scores. Use visual feedback from actual rendered files. If vision is unavailable, save contact sheets for a human or authorized vision reviewer. A reviewer is not independent if the same generation context merely grades itself.

## Gate 1: Technical integrity (critical)

Run `scripts/audit.py` on all final sprites/sheets. Check expected native sizes and pixel density, RGBA binary alpha, limited declared palette, nonblank sprites/frames, source path, stable anchor, frame rectangle sizes/bounds/nonoverlap, timing, socket positions. Inspect edge warnings and hold warnings. Check actual per-asset source and ensure intended animations are present; a manifest with no clips does not prove the requested clips exist. Do not drop frames/tests to force pass. Inspect source-specific constraints such as one-pixel outline, palette distribution, negative space, shared projection, alpha-mask boundaries. Rerender from source and compare outputs. Avoid claiming automated checking catches artistic problems or real clipping in every case.

## Gate 2: Visual review (critical for final art)

Use [visual-repair.md](visual-repair.md) for the actual v2 evidence tooling, patch comparisons, and matched A/B evaluation protocol. Inspect the v2 benchmark direction and before/after boards as examples, not a replacement for reviewing your output.

Inspect at 1x, at integer 4x, on light and dark backgrounds, and in actual project scene if possible. Use the same framing for comparisons. Rate dimensions only if helpful: 0 broken; 1 weak; 2 serviceable; 3 convincing; 4 excellent. This is subjective; target at least 3 in applicable dimensions. No average overrides a critical issue.

| Dimension | Inspect | Common repair |
|---|---|---|
| Silhouette/role | Can the player recognize class, species, weapon type instantly? | Rebuild primary masses, change stance or contour. |
| Proportion/anatomy | Head/body, limbs, joints, readable face, coherent scale | Correct silhouette and pivot first. |
| Palette/values | Clear separation on actual background, purposeful accent | Reduce noisy colors, strengthen large masses. |
| Material/lighting | Metal/cloth/hide distinguishable, consistent light | Use appropriate plane sizes and contrast. |
| Pixel craft | Crisp native grid, deliberate stair-steps, ink, no noise | Repair jaggies, isolated clusters and thickened corners. |
| Personality | Distinct design, not a generic recolor | Give role-specific shape, posture, accessory. |
| Motion | Stable size, real key poses, clean loop, limbs and gear alignment | Fix key pose, foot/hand anchors, timing. |
| Readability | Not lost in terrain or clutter | Rebalance contrast and remove decorative details. |

Compare to `assets/anchors/scavenger.png` only when that matches the project's chosen art direction. For a new asset use a style benchmark with its actual world scale. For animation view at least three cycles; inspect frame strips and key poses. For equipment check separately as an icon and held. For monsters compare telegraph and action poses on gameplay floor. Preserve a review note with concrete observed defects and images.

## Gate 3: Runtime (critical before claiming game integration)

Import PNG/sheets using native frame dimensions, nearest filtering, no smoothing/compression that changes pixel art, correct trim offsets and anchor. Play actual scene with camera zoom. Observe all required directions and transitions, held equipment, impact timing, no unwanted floating or clipping, performance and transparency. Check separate collision/footprints and event metadata. If the requested output is only an asset pack, report runtime NOT VERIFIED rather than claiming engine support.

## Bounded repair loop

1. Identify one or two highest-impact defects by location/pose. Preserve before image.
2. Hypothesize the cause (shape, contrast, palette, clipping, anchor, timing, wrong scale).
3. Change the source, not just an enlarged preview. Rebuild, audit, compare in identical conditions.
4. Keep the better version; repeat up to three repair rounds per batch unless owner sets another budget. Stop when a blocker remains and no new evidence is available. Do not manufacture a high score or silently lower the bar.

## Handoff report

Record: asset IDs, native sizes, genuinely distinct designs vs recolors, sheet/frame counts, clip list and directions, sources, palette, alpha policy, actual checks and commands, observed quality notes, review evidence, unresolved issues, whether playback/engine verification happened. `assets/benchmark/audit.json` demonstrates a technical report. It does not certify the benchmark as finished production art.

## V3 combat diagnostics

Read `references/combat-readability.md` and use `scripts/combat_review.py` for v3 humanoid clips. Use body-only/with-weapon silhouettes and weapon board, no-FX and FX filmstrips, anchor/reach/angle diagnostics, and event tests. Require no border contact, correct layer composition, valid blade sockets and clear key poses. Keep technical and aesthetic verdicts separate. A high or low mask overlap does not prove whether a silhouette is semantically distinct; examine the art.
