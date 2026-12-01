# Class-specific combat / v3.6

Do not apply a sword swing to every equipment type. Read the project's camera and actor scale first. Use the bundled east-facing class studies as editable references, not a complete animation system. They are 80x64 untrimmed action cells with ground anchor (30,47); actors are drawn directly at roughly 29-35 pixels tall. Keep the same native density across classes. Do not upscale the body or squeeze the weapon into a smaller frame. Re-author for other directions or body proportions.

## Mage: actively use the equipped weapon

- Default a staff-equipped attack to **staff_focus**, not an off-hand spell. The staff is the active weapon, not a decoration. Define the emission mode before producing poses. For an explicit off-hand/unarmed skill, the alternative mode is valid, but label it and do not call it a staff attack.
- Hold the shaft in the near hand. Raise the staff during charge, point the crystal toward the target, drive the armed shoulder/elbow forward, release from just beyond the crystal, lower the armed hand, and return to ready. Keep the other hand as support, not the source of the projectile.
- Keep a single native-grid shaft and crystal geometry across angles. `staff_grip`, `staff_butt`, `staff_gem`, `staff_tip`, and `spell_origin` are actual per-frame sockets. `staff_angle` is screen-space degrees from east; the east study charges near -90 and casts near 0. Keep the grip separate from crystal and guard, and preserve staff length.
- Require charge FX at the crystal; reject release effects placed at the off hand. Capture the release socket and direction once when `spell_release` fires. Move the projectile independently thereafter; never follow the recovering hand. Export `spell-projectile.png` (anchor 5,4) and use `action-east.json` emission_contract for integration. `optional-fx.png` is a local visual study; do not play its baked projectile and a runtime projectile simultaneously. `staff-cast-preview.gif` uses an extended stage to show travel, not a runtime simulation.
- Inspect `assets/benchmark-v36/staff-compare.png` and the new mage filmstrip. Reject an idle upright staff during an aimed staff attack. Review clear shaft grip, armed hand descent, unobstructed silhouette and origin. Adapt these mechanical thresholds to different projections, weapon types and spells instead of blindly applying east-facing rules. Use a separate authored recipe for wand, orb, book or two-handed staff casting.
- `class_combat_v35.py` is retained solely to reproduce historical V3.5 examples. Use `class_combat.py` for new staff attacks; legacy mage pose files need authored `staff_angle` and new grip/arm poses, not a silent conversion.

## Shield: guard, absorb and bash

- A shield face can legitimately obscure the hand. Show the back-grip/arm connection in a cutaway. Do not force a visible hand onto the front of the shield or let the shield hover apart from the arm.
- Raise the shield into guard; on contact, shift the body backward slightly; brace; on bash, extend the arm and step forward; lower into recovery. Differentiate guard and bash with the feet and torso, not only shield translation.
- The rear handle is an actual separate rendered attachment layer under the shield face. This study uses a center-gripped fantasy shield and a free off hand; it is not a strapped shield or sword-and-shield rig. Author their grip and straps separately as needed.
- `block_contact` and `bash_contact` are animation timing markers. Runtime game logic decides whether a hit is blocked or an attack lands. Avoid guaranteed damage merely because a frame event fires.

## Bow: two hands with different jobs

- The bow hand supports the bow grip; the drawing hand travels from nock to cheek. The elbows and shoulders follow the distinct jobs. Do not animate the bow like a sword rotating at one wrist.
- Draw one continuous curved bow shape with a readable handle; avoid a double-lobed B shape. The tips of the limbs flex modestly as the string is drawn. Draw a continuous string from upper tip through nock to lower tip.
- The actual nock coordinate must agree with the drawing hand, arrow tail and string. Pull distance increases through draw/aim. Keep the arrow length fixed across frames. At release, the arrow leaves the base layer, the string returns, and the drawing hand moves back before lowering.
- Export the `projectile_release` event and `projectile_origin` socket. Spawn a runtime projectile exactly once. Do not animate both an attached arrow and a released projectile after release. The optional FX sheet depicts the released arrow for visual review only.

## Tools and evidence

```bash
python "$SKILL_DIR/scripts/class_combat.py" --out /path/to/class-studies
python "$SKILL_DIR/scripts/class_combat.py" --kind bow --out /path/to/archer
python "$SKILL_DIR/scripts/class_combat.py" --kind mage --poses /path/to/poses.json --out /path/to/mage
python "$SKILL_DIR/scripts/selftest_classes.py"
python "$SKILL_DIR/scripts/selftest_staff.py"
```

Each output contains `entity.png`, `equipment-icon.png`, `action-east.png`, `action-east.json`, `poses.json`, per-layer sheets, `optional-fx.png`, `no-fx.gif`, `with-fx.gif`, `filmstrip.png`, `manifest.json`, `audit.json`, and `checks.json`. Source pose JSON is editable; geometry and style live in `class_combat.py`. Read the actual code for the schema. Frame duration, anchor, layer order, event frames and sockets are authoritative in JSON. The staff icon uses 40x40; the bow and shield icons use 32x32. All reuse actual equipped geometry without resampling.

Check `assets/benchmark-v35/lineup.png` and `grip-review.png`, then inspect each class filmstrip at 1x and integer zoom. Review no-FX poses first. Inspect the hidden shield handle with its face removed. For bow, verify string endpoints and nock at full draw and that the projectile is absent from base frames after release. For mage, verify the staff aims and emits from the crystal, the armed hand lowers after release, and the projectile does not track subsequent poses. Run the negative tests for upright staff, off-hand emission and misplaced release socket. All new base art uses binary alpha and named palette colors. Treat audit pass as mechanical evidence, not an aesthetic grade. The v3.4 downward-sword gate must not be reused blindly for these classes. New examples are profile-facing east only and are not yet complete four-direction, locomotion, hit, death or in-engine production sets.
