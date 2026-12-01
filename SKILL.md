---
name: pixel-entity-forge
description: Design, draw, animate, export and review original game-ready pixel-art characters, NPCs, enemies, creatures, bosses, weapons, armor, shields and icons. Use for tiny outlined sprites, layered equipment, sprite sheets, animation repairs, visual consistency, procedural asset pipelines and art-quality passes. Prefer deterministic code-authored 16x16 or 32x32 sprites and larger native action or boss canvases where justified. Includes Python/Pillow primitives, authored attack poses, hand stamps, wrist and grip checks, timed downward-slash follow-through, active staff-focus casting with crystal emission sockets, shield guard/bash, bow draw/release, four-direction combat rig, silhouette profiles, shared equipment geometry, separate pixel effects, native pixel patching, evidence boards and technical QA. Use on CPU-only development machines and coding agents, particularly when sprites look generic, blurry, noisy, flat, inconsistent or poorly animated.
---

# Pixel Entity Forge / v3.6 - Active Staff Combat Lab

Create assets that look deliberately designed at the size players actually see. Default to native-grid, near-black outlined adventure sprites with clear silhouettes, few intentional color clusters and expressive proportions. Follow an existing game's art bible instead when supplied. Never sacrifice the brief to the default style.

## 1. Establish the contract

Read the game's art bible, approved assets, runtime camera/scale, animation and equipment specs first. Inspect actual references. Agree on or declare a provisional style, native canvas, visible height, light direction, shared material ramps, ink thickness, padding, anchor and facing directions. A 32x32 frame is not a requirement that the character fills all 32 pixels. Honor exact dimensions, including non-square sizes; do not silently turn 246x256 into 256x256. Use a larger native boss canvas only when gameplay scale and silhouette justify it. Keep actor scale and world tile scale coherent. Save `style.json` for batches and preserve the existing baseline.

## 2. Route the work

Read only the relevant reference modules, relative to this SKILL.md.

| Task | Read |
|---|---|
| Style lock, shape design, palette, outlines, alternatives | [Art direction](references/art-direction.md) |
| Players, NPCs, humanoids, modular layers, outfits | [Characters](references/characters.md) |
| Slimes, beasts, flying enemies, dragons, bosses | [Creatures](references/creatures.md) |
| Weapons, armor, tools, icons and attachment points | [Equipment](references/equipment.md) |
| Key poses, 4-direction sheets, timing and combat tells | [Animation](references/animation.md) |
| Active staff casting, shield guard/bash, bow draw and release | [Class-specific combat v3.6](references/class-combat.md) |
| Hands stay high after downward slash, premature recovery or missing low finish | [Downward slash follow-through v3.4](references/followthrough.md) |
| Ambiguous hands, glued swords, fused two-hand grips, cuff and visor occlusion | [Handcraft grip pass v3.3](references/handcraft-grips.md) |
| Stiff sword attacks, weight transfer, silhouette without weapon, grounded side-profile studies | [Authored key poses v3.2](references/authored-keyposes.md) |
| Unnatural grip, floating swords, two-handed weapons, elbow and depth errors | [Grip and weight v3.1](references/grip-and-weight.md) |
| Weak strikes, short weapons, unreadable silhouettes, rig and FX | [Combat readability v3](references/combat-readability.md) |
| External skills and tested versus optional backends | [External combat references](references/external-combat.md) |
| Code tools, declarative recipes, export schema | [Pipeline](references/pipeline.md) |
| Real 32px rig, layer swapping, grip sockets, six actions | [Pose and equipment rig](references/pose-rig.md) |
| New creature silhouettes, weapon upgrade families | [Creature and equipment lab](references/creature-lab.md) |
| Reference analysis, pixel cluster editing, before/after boards | [Visual repair lab](references/visual-repair.md) |
| Visual review, failure repair, acceptance | [Quality gates](references/quality.md) |
| OpenCode, external tools, model/skill routing | [Agent integration](references/opencode.md) |

For stiff sword or greatsword motion, inspect `assets/benchmark-v32/compare.png`, `body-silhouettes.png` and `grip-zoom.png` within that same benchmark directory, then read the authored-pose module. This new study is east-only; preserve the four-direction production contract. For sword, greatsword or spear grips, also inspect `assets/benchmark-v31/compare.png` and `assets/benchmark-v31/grip-detail.png`. Reject bad base poses without VFX. For legacy combat, inspect `assets/benchmark-v3/before-after.png`, `assets/benchmark-v3/attack-phases.png`, `assets/benchmark-v3/review/silhouette-board.png`, and `assets/benchmark-v3/weapon-board.png` first. The v3 benchmark separates actor scale from action-frame canvas. Inspect `assets/benchmark-v2/contact-sheet.png`, `assets/benchmark-v2/direction-sheet.png` and `assets/benchmark-v2/before-after.png` for the updated default style. The v1 anchors and benchmark remain available for comparison and compatibility. They are original example anchors, not a mandate to reuse the same character design. Use `assets/palette.json` as a shared default swatch library, not all colors in every sprite. Read source files for real usage. Do not infer that benchmark examples cover every supported asset type or animation.

For grounded downward slashes, use `assets/benchmark-v34/greatsword-compare.png` and `sword-compare.png` as the current reference. The v3.3 high finish is a rejected regression, even though individual grip checks pass. Check the path of each armed hand and elbow through impact, drop, low finish, low hold and recovery. Never reuse the overhead windup pose for the low finish.

For profile sword grip repairs, inspect `assets/benchmark-v33/grip-compare.png` and `assets/benchmark-v33/pose-compare.png` first. They are rendered comparisons, not generated reference illustrations. Prefer authored native hand stamps with explicit wrist-side contact and visible grip clusters, then adjust whole-body poses and depth.

For non-sword class actions, inspect `assets/benchmark-v35/lineup.png`, `grip-review.png` and the per-class filmstrips. Use the class-specific combat module rather than adapting a generic sword arc. In bow studies, keep string endpoints, arrow nock and drawing hand synchronized and remove the base arrow after release. Shield grips may be intentionally hidden behind the shield face; review a cutaway. For a staff-equipped mage, use `assets/benchmark-v36/staff-compare.png` and the current staff-focused clip. Charge the crystal, aim the staff at the target, emit from the tip, then lower the armed hand. The old passive staff/off-hand cast is a rejected default for a staff attack; use it only when an explicitly unarmed/off-hand spell is requested. The new examples are east-facing studies, not complete production sets.

## 3. Make a golden benchmark before a batch

1. Write a one-sentence role and two or three silhouette alternatives. For a new art family, draw at least three small alternatives; vary shape and value structure, not just color. For a simple approved-style request, one strong draft plus targeted refinement is sufficient.
2. Draw on the native grid. Construct silhouette, large light/shadow masses, material planes and then two or three identity details. Use readable internal separation; reserve the strongest dark line for outer contour and occlusion. Avoid rounded blob-only anatomy, randomly noisy outlines, indiscriminate dithering and generic palette swaps.
3. Compare candidates at 1x and an integer nearest-neighbor scale on light/dark and actual game ground. Compare with the approved actor or item scale. Keep the best candidate, record why, and refine one defect at a time.
4. Build real poses and equipment sockets, not repeated still frames moved around. Animate only the necessary parts. Verify actual playback and frame-by-frame continuity. Use a stable ground anchor and explicit durations. Keep optional effects separate from base sprites.
5. Export original PNG, untrimmed sheet, exact frame metadata, reproducible source, palette, placement/grip/anchor data, preview and asset provenance. Keep inventory icons separate from equip layers. Do not pretend a PNG is an editable layered project.
6. Run the technical audit, then inspect visually and verify target runtime when available. Reject failed critical checks even when art looks good. No synthetic score replaces observing output. Repair up to three focused rounds, preserving the best revision. Report remaining limits.

## 4. Use the real tools

Run Python 3.10+ with Pillow 9.1+ (prefer a project venv). Resolve SKILL_DIR to this skill's actual directory. Do not assume the current working directory is the skill directory. Write into the assigned project asset directory, not the skill installation. No root, network, GPU, model endpoint or paid API required for the bundled tools.

```bash
python "$SKILL_DIR/scripts/make_benchmark_v2.py" --out /path/to/project/art/benchmark
python "$SKILL_DIR/scripts/audit.py" /path/to/project/art/benchmark/manifest.json --source-root "$SKILL_DIR"
python "$SKILL_DIR/scripts/pose_engine.py" --preset crownless-knight --layers --gifs --out /path/to/project/art/knight
python "$SKILL_DIR/scripts/review_board.py" /path/to/project/art/knight/manifest.json --asset crownless-knight --clip attack --direction east --out /path/to/project/art/review-knight
python "$SKILL_DIR/scripts/render_recipe.py" "$SKILL_DIR/assets/recipes/gemblade.json" --out /path/to/project/art/gemblade
python "$SKILL_DIR/scripts/audit.py" /path/to/project/art/gemblade/manifest.json
python "$SKILL_DIR/scripts/selftest.py"
python "$SKILL_DIR/scripts/selftest_v2.py"
python "$SKILL_DIR/scripts/combat_rig.py" --preset crownless-knight --out /path/to/project/art/combat
python "$SKILL_DIR/scripts/combat_review.py" /path/to/project/art/combat/manifest.json --out /path/to/project/art/combat-review
python "$SKILL_DIR/scripts/beast_combat.py" --out /path/to/project/art/beast
python "$SKILL_DIR/scripts/selftest_v3.py"
python "$SKILL_DIR/scripts/grip_rig.py" --weapon greatsword --out /path/to/project/art/grip
python "$SKILL_DIR/scripts/selftest_grip.py"
python "$SKILL_DIR/scripts/make_keypose_review.py" --out /path/to/project/art/pose-review
python "$SKILL_DIR/scripts/keypose_lab.py" --weapon greatsword --out /path/to/project/art/heavy-slash
python "$SKILL_DIR/scripts/selftest_keypose.py"
python "$SKILL_DIR/scripts/handcraft_lab.py" --out /path/to/project/art/hand-review
python "$SKILL_DIR/scripts/selftest_handcraft.py"
python "$SKILL_DIR/scripts/selftest_followthrough.py"
python "$SKILL_DIR/scripts/class_combat.py" --out /path/to/project/art/class-studies
python "$SKILL_DIR/scripts/selftest_classes.py"
python "$SKILL_DIR/scripts/selftest_staff.py"
```

For east-facing grounded sword and greatsword studies, prefer the v3.4 handcraft renderer over the old grip renderer. It preserves the v3.2 pose schema and v3.3 hand stamps, but adds an intermediate drop pose, low finish and a timed release gate. Use `--poses` to customize; legacy high-finish downward-slash sequences now intentionally fail export. Inspect `followthrough-report.json` as well as actual renders. Do not generalize its single direction to a complete top-down animation set.

Prefer authored body silhouettes and weapon-specific key poses over a socket-only motion for any art-critical strike. The v3.2 grounded profile benchmark includes editable pose JSON and export-time mechanical checks. Use it for profile motion experiments; do not substitute its larger cell or single direction for a full top-down pack. Retain v3.1 grip rig for compatible sword, greatsword and spear idle/walk/attack and manually improve stiff poses in required directions. Inspect bare poses and both hands before adding VFX. Its fixed-length limb solving and guard/handle separation repair specific v3 grip defects; it is a reference, not automatic aesthetic approval. See the v3.1 module for export metadata and limitations. Use the legacy v3 combat rig for other weapon/action coverage, but manually review grip and anatomy and repair before promoting. Preserve the visible actor pixel density, but use a padded action frame when reach requires it. Never shrink a blade to fit an arbitrary 32px frame. Follow the project frame/anchor contract and record migration decisions; do not silently substitute larger frame cells. For legacy 32px frame contracts, use the v2 rig or explicitly approve an adapter. Use the v2 rig for compatible humanoids and the creature lab for examples of different anatomy and weapon tiers. A new enemy species, large boss, major equipment category or new camera projection requires new source art and poses; do not force it into the reference rig. Use pixel patches for local corrections, preserving the unmodified source and exact patch. Do not apply a still-image patch to an animated family without propagating and reviewing every affected frame. For custom art, write editable JSON using `render_recipe.py` or write a dedicated Python recipe importing `pixelkit.py`. The library supplies integer primitives, matrices, layers, outlines, sheets and previews; it does not automatically invent beautiful silhouettes. Use manually chosen pixel clusters and key poses. Do not batch-generate variations until the style benchmark is reviewed. Copy/adapt the example source if useful; do not ship example art unchanged by default.

## 5. Keep agents and scope under control

Assign one art director to lock the style and approve the benchmark; give character, creature and equipment workers separate output paths, a shared palette/scale and explicit deliverables. Have a reviewer inspect actual images and animations separately when possible. Use native project skills and tools when relevant. Only add external repositories after inspecting capability, version and license. If no vision-capable inspection is available, label aesthetic review pending and preserve previews for a reviewer. If the user only wants one asset, do not build an editor or a hundred-asset generator.

## 6. Require review evidence, not just generation

Render a role silhouette on the same background as the baseline, inspect 1x and integer 4x, and compare actual before/after images. For each important action inspect all required directions, at least three playback cycles when possible, hand contact and impact frame. Run `review_board.py` to produce filmstrips and measurable pixel differences; use its data to investigate defects, not as an automatic beauty grade. Use `cluster_edit.py` to fix clusters, outline corners, highlights or eye placement when changing a whole polygon would damage the form. The reference-analysis tool reports bounds, palette and occupancy, not learned semantics or transferred style. Apply at most three focused repair rounds and record the concrete defects. Use an actual vision-capable reviewer or mark visual quality pending.

## 7. Reject weak combat art before VFX

Review the character without effects and separately without the weapon first. Require weight transfer in the body silhouette, readable hands, distinct light/heavy stances, and motion appropriate to the camera. In a grounded profile, reject a blade crossing the floor unless a deliberate ground-impact action is authored. Inspect actual rendered glove pixels, not just socket coordinates. Check that a forearm joins a distinct wrist, that fingers cover the shaft and not the guard, that both hands remain distinguishable, and that the face is not unintentionally obscured. Require distinguishable ready, anticipation, windup, contact, follow-through and return poses. For a grounded downward slash, require the weapon hand(s) and elbows to descend to a low finish near the pelvis, hold low before recovery, and reject premature upward rebound. The thresholds in v3.4 are calibrated only to the bundled east-profile sword/greatsword study; adapt the motion contract to different cameras, body scales and attacks. Check that the weapon extends past the body silhouette during the strike, remains attached at the grip, and uses the same source geometry as its inventory icon. Inspect silhouette-only views without weapons too. Use the attack phase board, angle/reach diagnostics and negative tests in v3; these are technical evidence, not an aesthetic classifier. Only then add a separate swept effect, timed to the blade path. Trigger hitstop and target impact effects only when runtime collision confirms a hit. The benchmark stores hints, not executed game behavior. If no visual reviewer is available, do not approve art on a mechanical score.

For non-sword combat, require class-specific action contracts: bow nock/string/grip contact and release, shield rear grip and guard/bashing/lowering, mage active staff grip, charge at the focus, aim, release from its tip and armed-hand recovery. Reject a staff-based attack if the spell originates at a free hand while the weapon stays idle. Select an explicit emission mode before animating any equipped caster; use wand/orb/book-specific poses and sockets for other focus types. Keep projectile and spell FX separate. Do not apply downward-sword hand descent heuristics to a raised shield, a drawn bow, or an unrelated magic action. Inspect the base animation, silhouettes and equipment cutaways before effects.

## Completion

Deliver actual requested assets, reproducible recipe/code, native sizes, clip counts, timing and source links. Record technical validity, visual review and engine integration separately, plus any intentionally held frames or border exceptions. Do not claim that a script execution, file count or palette check proves artistic quality. Return the best verified output within the scope.
