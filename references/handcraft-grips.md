# Handcraft grip pass (v3.3 foundations)

The current `handcraft_lab.py` defaults to the repaired v3.4 grounded downward slash; see [followthrough.md](followthrough.md). Historical v3.3 renders are preserved for comparison, and `LEGACY_POSES` is a rejected motion regression, not an export preset.

Fix readability at the actual actor scale before improving effects. A matching hand socket does not prove a convincing grip. Inspect `assets/benchmark-v33/pose-compare.png` and `grip-compare.png`; these compare the actual v3.2 and v3.3 code outputs without VFX. The benchmark is an east-facing grounded profile, not a top-down four-direction production set.

## Author the hand, not only the sword

- Establish shoulder, elbow, wrist and palm as different points. Keep upper/lower arm lengths and projected elbow choice believable for the camera. Join armor masses with one exterior outline rather than fully outlining every segment into beads.
- Paint a small, asymmetric closed fist with a blade-facing thumb and a finger crease. At 32px actor scale, suggest fingers with two or three intentional clusters; do not attempt five tiny fingers. Use a distinct glove material ramp, preserving the existing game palette when possible.
- Use separate cardinal/diagonal 5x5 stamps as a starting point, with exact quarter-turns and a declared shaft axis. A hand stamp is a template, not anatomy for every grip. Redraw for different wrist orientation, open hands, bows, guns, casting and poles. Use a distinct off-hand stamp or authored shape as needed.
- Locate the wrist on the elbow-facing palm edge; stop the tapered bracer there. Keep a readable cuff, a small dark seam and a coherent forearm. Do not terminate a long metallic bar at the middle of a weapon or rotate a whole hand-and-arm as a rigid sword part.
- Place the guard ahead of the thumb and the pommel behind the fist. Let fingers overlay the grip; let the grip disappear under the fist instead of leaving a hole. Check the drawn guard and blade pixels, not just the guard center. For two hands, assign two distinct palm regions, preserve their spacing, and leave readable separation. Allow deliberate occlusion, but do not let both gloves look like a continuous tube.
- Solve depth as part of each pose: rear arm behind the body when appropriate, helmet above shoulder, weapon in front of arm when appropriate, hands above the grip. Check visor/face visibility and avoid accidental tangencies. Reposition the authored grip if changing layers cannot fix the anatomy.
- Judge ready, windup, strike, follow-through, recovery individually and at intended speed. Weaponless motion and no-FX playback must remain readable. Change pose first, not effect size.

## Run the benchmark or customize

```bash
python "$SKILL_DIR/scripts/handcraft_lab.py" --out /path/to/project/art/hand-review
python "$SKILL_DIR/scripts/handcraft_lab.py" --weapon greatsword --out /path/to/project/art/hand-swing
python "$SKILL_DIR/scripts/handcraft_lab.py" --weapon sword --poses /path/to/poses.json --out /path/to/project/art/custom-swing
python "$SKILL_DIR/scripts/selftest_handcraft.py"
```

The pose JSON uses the existing v3.2 schema. Edit a copy of exported `poses.json`; first/last ready pose must agree. The current default adds a drop frame and lower follow-through poses to both clips. The v3.4 export additionally writes a timed follow-through report. The CLI emits an 80x72 padded action sheet, exact millisecond timing, anchor, wrist/grip sockets, layer sheets, static weapon icon, GIF and a per-frame report. The body remains approximately 28 native pixels tall. Copy and adapt the hand stamps and material ramps in code for your own art family. Do not impose this palette on a different project.

## Review and mechanical limits

Require real cuff/palm overlap, multiple handle-contact pixels, visible palm center and interior color clusters, disjoint two-hand grips, sufficient visible crossguard pixels, no glove on blade/guard, visible profile visor, binary alpha and valid padding/floor. Inspect actual full frames and recompose exported layers. These are mechanical proxies; they do not certify anatomy, beautiful animation or actual 3D hand contact. The visor rule belongs to this specific helmet study; adapt it for intentional head occlusion or different cameras. The renderer uses authored pose coordinates plus existing projected elbow solving. It is not a universal hand rig or a motion-capture system.

Keep v3.1/v3.2 available for regression and other camera coverage; use v3.3 as the preferred grip study when repairing profile sword combat. For top-down attacks or other weapons, author and test new poses and hand stamps; do not claim v3.3 covers untested directions, tools, creatures or magic. If a new scene requires asymmetric left/right equipment, author both directions rather than silently mirroring.
