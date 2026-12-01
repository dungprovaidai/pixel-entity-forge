# Pixel Entity Forge V3.6 - Active Staff Combat

## Defect and repair
V3.5's mage held a stationary vertical staff in the far hand but emitted spells from the free hand. That can suit an off-hand spell, but is wrong as the default staff-based attack. V3.6 makes the staff the active weapon. The near hand drives the crystal staff through ready, gather, charge, aim, cast, follow-through, settle and recover. The release is horizontal toward the target, with the hand below the face. The same staff geometry is drawn at native resolution for every angle and the icon; no image model or resampling of the source is used.

- Nine authored frames (including repeated ready); 80x64 cells, ground anchor (30,47), original actor density retained.
- Crystal charge follows `staff_gem`; `spell_origin` is one native pixel beyond the horizontal crystal tip at cast. Fixed release coordinates and direction remain independent of the recovering staff. `spell-projectile.png` is an independent asset (11x9, anchor 5,4).
- `action-east.json` retains the `spell_release` event and adds an explicit `staff_focus` emission contract. `optional-fx.png` is preview-only; do not double spawn effects and engine projectiles. Extended-stage GIF shows flight using the same projectile sprite and authored pose timing. It is not an engine recording.
- Negative tests reject an upright staff at release, a free-hand origin, and mispositioned projectile pixels. Existing grip, floor, palette, alpha, bounds, sheet reconstruction and class checks remain.
- All 60 unit tests passed (54 prior + 6 new), including reruns after lowering the casting arm. New mage manifest audit PASS. V3.5 mage source retained as `class_combat_v35.py`; historical assets retained. New default uses `class_combat.py`. Old custom mage pose JSON needs explicit migration to staff-angle and grip coordinates.

## Limitations
East-facing only. The shoulder/torso animation remains relatively simple; the preview uses nine discrete frames and is not evidence of full continuous runtime behavior. No engine integration, other directions, or VPS run verified. Legacy off-hand casting remains suitable only when deliberately specified. Bow, shield and sword source art is preserved; the new active staff work does not add wand, orb or spellbook recipes. Subjective visual inspection of filmstrip and same-scale comparison only, not independent human art approval.
