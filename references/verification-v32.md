# V3.2 verification and self-critique

## Findings from the exact V3.1 package

The comparison filmstrip showed that valid grip sockets and joint lengths alone did not produce a convincing swing. The old heavy sword rotated around nearly stationary shoulders. The windup blade and gloves overlapped the face, and its projected blade extended below a flat ground line in follow-through. The original art is still useful for top-down prototypes, so it remains included unchanged.

## Changes and evidence

- Added a separate, original side-profile knight study using manually authored shoulder/hip/foot/elbow-hint coordinates, native pixel head clusters, tapered armor segments and trailing cape. Visible body stays at approximately 28px height in ready. Action canvas is 80x72, anchor (36,48); not a drop-in replacement for a 32x32 or 64x64 frame contract.
- Separate one-handed and two-handed attack poses. 10 and 11 exported frames respectively; total durations 880ms and 1285ms. Added intermediate cut before contact, wider front stance, lower recovery posture, no VFX. Identical opening/ending ready poses explain one repeated frame per clip.
- Mechanical gates run when exporting, including actual visible grip center, guard exclusion, projected limb reach, fixed blade length, binary alpha, padding and flat ground constraint. JSON pose edits are consumed by the tool. The blade stays on or above ground in all 21 benchmark frames. The two-handed grip shares one rigid handle.
- Inspected actual comparison, body-only silhouettes and grip zoom, and repaired raised grip position, clipped frame margins, abrupt angle changes, blade/floor intersections and hand contrast. Static visual self-review only; no independent reviewer or continuous playback observation.

## Executed tests

All 30 tests pass: V1 5, V2 8, V3 7, V3.1 5, new V3.2 5. The two new generic asset audits pass with 0 errors and one ready-pose repetition warning each (9/10 unique sword, 10/11 unique heavy). New tests cover 21 authored frames, invalid input rejection, visible holding contact, rear-foot stability at strike/follow, silhouette changes, actual layer reconstruction, editable JSON roundtrip and phase metadata. Test environment: Python 3 with Pillow; existing legacy code can emit Pillow getdata deprecation warnings, not test failures.

## Remaining defects and scope

The example is stylized rather than physically simulated, and both hands may still merge visually at small zoom even when the rendered center pixels are valid. The raised sword can overlap some helmet/arm pixels in profile. Head/armor art changed relative to the V3.1 example, so the before/after is a comparison of techniques and poses at the same pixel density, not a controlled same-character A/B test. New clips are only east-facing attack studies; all earlier directions/actions remain available in their original tools, not upgraded by this release. Other weapon types and creatures have not been redesigned. No actual game runtime, external skill runtime, OpenCode VPS or independent agent A/B test was run. GIFs are rendered previews, not gameplay footage. Subjective art quality is not automatically certified by the mechanical checks. Review before using in production.
