# Authored key poses (v3.2): weight and visible grip

## Diagnose the right problem

The v3.1 reference corrected handle sockets and approximate limb lengths, but many poses still looked like a weapon orbiting an upright body. Inspect `assets/benchmark-v32/compare.png` against the previous `assets/benchmark-v31/compare.png`. V3.2 is a new side-profile character study at the same native pixel density, not a recolor or an exact repaint of the crownless knight. Do not mistake its geometry checks for a professional animator's approval.

Before designing any attack, draw three body-only silhouettes: loaded posture, impact, and deceleration. Show which leg supports the body and where the shoulder line and pelvis are. At native gameplay size, remove the weapon and check if the pose still conveys the intended action. If the pose only reads because of the sword or FX, redraw it. Use visible negative space between the head and lifted arms where the camera permits. Do not bend a wrist to compensate for a missing shoulder or elbow movement.

## Author motion, then solve attachments

1. Choose the camera and the action. The included profile study has a flat ground plane and a 28px-high standing character inside an 80x72 padded action cell. Keep scale and ground anchor `(36,48)` fixed. This is not a drop-in 32x32 or v3.1 64x64 animation; provide a runtime adapter or author at the agreed dimensions. For top-down views, use the project's projected depth rather than applying the side-view floor test blindly.
2. Author the shoulder line, pelvis, front and rear knees and feet, primary grip, elbow preference, weapon angle, free hand/secondary elbow, cape drag and head shift per key pose. Start with `assets/benchmark-v32/{sword,greatsword}/poses.json`. The two weapon clips have separate load, windup, cut, strike, follow and recovery poses. A two-handed sword uses a slower load and longer brace; a one-handed sword leaves the free arm behind the chest. For a new body or weapon family, design its own forms and motion rather than stretching this preset.
3. Check the arc with intermediate key poses. Large angle changes or a sudden translation between held poses should be addressed by moving the shoulder and hand, then adding a purposeful transition. Do not duplicate frames just to reach a target count. Use short active frames and longer anticipation/recovery as appropriate. An exact ready return may be intentionally duplicated.
4. Render an actual profile head (native pixel matrix), leaning chest, tapering armor segments, knee/boot forms and trailing cape. Use authored elbow hints and select valid lattice elbows near them; the solver is a constraint, not an art director. Draw a readable hand and cuff. Keep knuckles distinct from the crossguard. Show both contacts on the same rigid handle for a heavy sword. Render the icon from the same weapon geometry. Order body, far arm, weapon and glove based on pose; do not assume a visible anchor proves the glove is visible.
5. Review the result on a grounded scene with FX disabled. Check `compare.png`, `body-silhouettes.png`, `grip-zoom.png` and both `*-ground.gif` files, plus native frames. Inspect at least three actual cycles when a playback tool is available. Fix body posture first; polish the blade and FX after. Mark motion review pending when only filmstrips are available. Keep VFX on separate layers and make the game decide actual hit outcomes.

## Commands

```bash
python "$SKILL_DIR/scripts/make_keypose_review.py" --out ./art/keypose-review
python "$SKILL_DIR/scripts/keypose_lab.py" --weapon greatsword --out ./art/heavy-attack
python "$SKILL_DIR/scripts/keypose_lab.py" --weapon greatsword --poses ./art/my-poses.json --out ./art/heavy-attack-revised
python "$SKILL_DIR/scripts/selftest_keypose.py"
python "$SKILL_DIR/scripts/audit.py" ./art/heavy-attack/manifest.json
```

Copy the pose JSON into project-owned source before editing; `--poses` consumes edited values. The schema is demonstrated by `poses.json`; all coordinates are integers relative to the ground anchor, angle is integer degrees in screen space, and `ms` is exact runtime duration. `other_hand` is null for the two-handed preset, because its position is derived along the rigid handle. This particular grounded template requires feet on the floor throughout; for steps in the air, leaps, other projections, or new body proportions, author a new renderer/check contract instead of weakening this gate. The tool rejects unreachable arm targets, cropped frames, blade crossing the flat floor, invisible holding hand centers, guard overlap and invalid phase contracts. It emits `mechanical-report.json`, PNG, untrimmed sheet, layers, pose source, per-frame sockets/order, metadata and a GIF. Source renderer is `scripts/keypose_lab.py`; the JSON alone is not a layered source file. Run in a Python/Pillow environment. Avoid output into the installed skill directory.

## Limits

Only east-facing attack studies (10 sword frames, 11 greatsword frames) are newly authored. No new west/north/south, walk, run, spear or monster actions are implied. Preserve the earlier four-direction tools and do not silently promote this profile study into a full top-down character pack. True hand rotation, shoulder twist and cloth shape still have room for improvement. The two hand centers are visible in the benchmark, but a viewer may still see overlapping armor masses at 1x. A pass on the pose validator is not aesthetic approval. Review art with the actual game camera and do not promote an unreviewed direction. No third-party runtime or independent model review was executed for this release.
