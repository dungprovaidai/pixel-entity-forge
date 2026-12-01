# Grip, arm anatomy and believable weapon handling (v3.1)

A large weapon and a long trail are not evidence of a good strike. Review the base character at gameplay size with effects disabled. The v3 benchmark placed a sword guard close to the grip and used midpoint elbows; the resulting arm and hand could read as a sword rotating around a stationary glove. Keep the v3 scripts for compatibility, but use `grip_rig.py` as the reference for sword/greatsword/spear handling.

## 1. Block contact and posture before painting

- Define a local weapon coordinate system: grip center at 0, blade in the positive axial direction, pommel negative. Build the guard forward of fingers; never attach the hand to the crossguard or blade. Define secondary grip separately for two-handed equipment.
- Pose the shoulders, elbows, wrists, both feet and torso before rotating the blade. Do not move a grip beyond its anatomical reach. The bundled 32px-scale example uses two projected 5px limb segments with 3.8..6.2px raster tolerance; different body proportions require new lengths. Use a controlled elbow preference and inspect the chosen bend, not just a solved distance.
- For two-handed gear, both hands must touch the same rigid handle at different points, with arms reaching those points independently. A free hand on one-handed weapons should not masquerade as a second holding hand. Draw a distinct knuckle cluster and cuff. Preserve a readable length of handle between fingers and guard.
- In profile, separate the near and far arms and use a profile torso. In front view, preserve which side is the dominant hand; in rear view, put gear and arms on the occluded side of the torso and let only physically plausible portions appear. Never make a character look as if they are holding a sword through the back of their cape. The demo mirrors east for west; true handedness and asymmetric gear need an authored west pose.
- Draw feet and weight shift at anticipation and impact. Keep a planted foot stable when the action calls for it. A 64px action cell preserves the 32px-scale body and gives the weapon room; keep the (32,44) ground anchor throughout. For one-handed sword vs heavy greatsword, author different effort/timing/stance in production; the demo shares initial slash poses while contact and geometry differ. A spear uses a separate linear thrust.

## 2. Mechanical gates vs visual gates

Run `selftest_grip.py`. It validates 3 presets x 3 weapons x 4 directions x 20 frames = 720 sampled frames; check actual pixels at grip centers, guard exclusion, fixed arm segments, blade reach, padding, binary alpha, contact and exact layer reconstruction. Reconstruct exported frames from per-frame layer order. An occluded hand can legitimately be hidden in the rear view, but inspect front/side poses where fingers should be visible. Do not treat numeric contact as proof of natural posture.

Manually review:
1. Ready at 1x: identify which hand holds the weapon, where grip ends and blade begins. Can you see a clear handle or glove? Reject floating metal or apparently grasped blade.
2. Windup: keep the weapon from covering the face unnecessarily. Inspect shoulder/elbow bend, torso turn and stance. Compare actual weapon tip path, not a trail.
3. Strike: look for extension and weight transfer without hyperextension; check both fists for two-handed weapons. Reject stretched arms, detached hands, sword orbit or giant guard hiding all fingers.
4. Recovery: maintain contact through every frame; return to ready without teleporting weapon. Inspect actual playback before approval.
5. North and south: check foreshortening and depth. Full production animations need authored camera-specific poses; do not paste the exact same side silhouette on every direction.

Only after no-FX review passes, derive optional trail/impact timing from validated contact and tip paths. V3 FX can serve as inspiration but is not automatically compatible with these new metadata files. No FX is included in this grip benchmark intentionally. For new weapons (axe, bow, staff, hammer), implement grip geometry and weapon-specific poses rather than blindly changing the blade model. Existing v3 axe/dagger/staff and creature modules are preserved, not claimed corrected by this release.

## 3. Usage

```bash
python "$SKILL_DIR/scripts/grip_rig.py" --weapon greatsword --out ./art/knight-grip
python "$SKILL_DIR/scripts/grip_rig.py" --weapon sword --preset scavenger-v2 --out ./art/scavenger-grip
python "$SKILL_DIR/scripts/selftest_grip.py"
python "$SKILL_DIR/scripts/audit.py" ./art/knight-grip/manifest.json
```

Output: 64x64 untrimmed spritesheets for idle (4), walk (8), attack (8), all four directions; weapon icon from shared geometry; actual per-layer PNGs; per-frame socket positions and `layer_order_by_frame`/`layer_files`; manifest and original config. Use the fully composited PNG sheets in engines without per-frame layer-order support. The v1/v2/v3 generic `audit.py` checks image/clip basics but does not know dynamic layer order; `selftest_grip.py` independently checks actual exported reconstruction. Build the runtime adapter explicitly. Look at `assets/benchmark-v31/compare.png`, `grip-detail.png`, `directions.png` and the GIFs before choosing this route. Example only: no engine integration, motion capture, human artist review or external A/B study has been performed.
