# Grounded downward slash: follow-through repair (v3.4)

## Diagnose the actual problem
The old v3.3 greatsword contact grip is at y=35, follow y=36, brace y=35 (pixels in an 80x72 frame). The second hand actually rises after impact. The blade points downward but the hands stay high. Individual valid grips are not proof of valid choreography. Compare the real `assets/benchmark-v34/greatsword-compare.png` and `sword-compare.png`. Keep the actor's native pixel scale, original palette, weapon geometry and ground anchor.

## Author the motion, not a spinning weapon
- Ready and overhead windup may have elevated hands. Establish a readable contact pose with arms driving the weapon. Do not interpret every attack as a downward cut: this motion contract is for a grounded side-view downward slash.
- Add a short drop pose immediately after contact. Lower the wrist(s), elbow(s) and shoulder through the arc. Move the torso and hips with the step. The hand must not remain pinned near the visor while the blade rotates down. Show the elbow as a bend rather than a straight metallic rod.
- At follow-through, the primary hand is near hip height. For a two-handed grip, BOTH hands must descend along the shared shaft and preserve separation. Keep the face readable; do not paint the second hand through the helmet. A small forward lean and bent knees support the release of force.
- Hold a low settled pose (`settle` for sword, `brace` for greatsword). Do not lift the hands until this hold ends. Recovery progressively brings the hands back to a comfortable ready stance. Do not cut straight from high hands to idle or snap the blade upward during the low hold.
- With a long blade and a grounded side-view finish, lower the grip and use a shallower downward blade angle to preserve floor clearance. Never shorten the sword, raise the hands back to head level, or let the tip penetrate the floor just to fit the canvas. Deliberate ground impacts require their own contract.
- Inspect every full pose without FX; remove the weapon for an arm/body-only sequence. Review the timing at native scale; frame-by-frame comparisons reveal geometry but cannot establish the perceived speed and weight of playback.

## Run the updated production path
```bash
python "$SKILL_DIR/scripts/handcraft_lab.py" --out /path/to/review
python "$SKILL_DIR/scripts/handcraft_lab.py" --weapon greatsword --out /path/to/asset
python "$SKILL_DIR/scripts/handcraft_lab.py" --weapon sword --poses /path/to/edited-poses.json --out /path/to/asset
python "$SKILL_DIR/scripts/selftest_followthrough.py"
```

The source schema and native 80x72 frame with anchor (36,48) are unchanged. The clips now have 11 and 12 frames, including first/last ready. Use `attack-east.json` rather than hard-coding frame counts, hit indices or uniform frame durations. The two clips preserve the same source weapon geometry as before. `LEGACY_POSES` reproduces v3.3 for the review and negative tests only.

## Mechanical gates (calibrated for this benchmark)
`validate_followthrough()` runs on rendered frames before PNG/sheet publication. It supplements the existing pixel-level hand/guard/cuff/floor checks. Screen y increases downward.
- Follow must start within two frames and 110 ms from contact onset. Each armed grip must descend by >=4 pixels before follow.
- From strike through low hold, no grip may rise more than one pixel between adjacent frames. Both hands are checked for greatsword.
- In every follow/low-hold frame, grip y >= shoulder y + 3, grip y >= hip y - 2, grip y >= the lowest visible row of the head layer. The elbow is at least 2px below the shoulder and projected bend is 45-155 degrees (shoulder/elbow/wrist).
- Low follow + settle/brace duration >=70 ms before recovery. The start/end ready poses must match; guard visibility, layer reassembly, padding and floor checks still apply.
- `followthrough-report.json` stores each checked hand, grip, shoulder, head, hip, elbow and descent value. Old v3.3 clips pass per-frame grip checks but are intentionally rejected by the new temporal gate. A fail blocks export. Do not bypass the gate by editing metadata alone.

These are local art-production heuristics, not universal human anatomy. Re-author and calibrate for other body sizes, projections, attack types, one/two-handed variants or aerial moves. A numerical pass cannot establish an artistically satisfying animation. The new benchmark is east-only and requires actual in-game review before promotion to a production top-down set.
