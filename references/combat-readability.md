# Combat readability v3 (legacy)

For sword, greatsword and spear handling, prefer the v3.1 grip reference and read [grip-and-weight.md](grip-and-weight.md). Do not approve the old guard-at-grip poses simply because the legacy audit passes.

## Start with a motion contract

Preserve world pixel density and actor proportions. Distinguish the visible body design from the untrimmed cell: a 32px-scale character can require a 64x64 or 80x80 combat cell to hold an extended weapon. Use the same declared ground anchor throughout the whole clip set; never center each frame by its opaque bounds. Record the native canvas, feet/anchor, direction, animation phase, hand/weapon sockets, duration and effect policy. If the project demands fixed 32x32 action cells, export held gear and effects separately or choose another explicitly compatible strategy. A padded action cell is not a request to increase visual actor size or world collision.

## Work on silhouette before color

- Draw role-specific outer masses (crown and broad angular armor, tall plumed narrow sentinel, asymmetric flowing scarf, hooded lightweight rogue). Separate the feet and important limbs by negative space when the projection permits. Avoid mere recolors.
- Review a solid body silhouette without the weapon, then with it, at 1x and 3-4x. Use the same anchor, camera and background across the lineup. Different roles can intentionally share a family; raw mask overlap is a diagnostic only.
- Build the weapon in local grip space. Model tip reach, shaft/handle, guard and material planes. A wide blade, asymmetric axe head, long spear, short dagger and gem staff must read as different forms before rarity color. Generate inventory icons from the same geometry. Use a separately authored icon when necessary, but compare its shape and features to the held art and document the exception.

## Block attacks with key poses

Author ready -> anticipation -> windup -> strike -> follow-through -> settle -> recover -> ready. The reference greatsword uses a 145ms held windup, 45ms strike, 65ms follow-through; tune these timings to the weapon and gameplay. Do not force all weapons into sword motion. A spear retracts, thrusts and recovers along a line; a staff may need casting, a bow draw/release and a hammer heavy impact. The reference supports sword, greatsword, axe, dagger and spear attack poses; staff geometry is present but a casting action is not implemented. Do not label these missing actions as supported.

Draw the torso weight shift, shoulder, elbow, grip, foot contacts and clothing response. Preserve the physical weapon length and redraw at integer angles; inspect staircase contours and reauthor key frames when needed. Move weapon behind or in front of the body intentionally. Do not erase the weapon because it overlaps the body. The strike silhouette must be recognizable without VFX. Confirm the return pose matches the idle entry pose and avoid unrelated root motion.

## Effects and gameplay separation

Use an optional swept ribbon following the *measured* previous and current tip paths; no generic full circle around the character. A spear uses directional streaks instead of a sword arc. Taper the ribbon, keep bright edge brief, and let it disappear during recovery. Effect layers must never determine damage. Use `impact_window_start`/`impact_window_end` with the exact frame index; the runtime owns hitboxes, one-hit-per-target rules, wall collision and hit confirmation. Apply the suggested hitstop on confirmed impact only. The preview is not a combat engine or a proof of game hit registration.

## Tool usage

Resolve SKILL_DIR and output directories before running. Read `combat_rig.py` and `beast_combat.py` as reference source. Four presets contain original shape profiles. Customize `--config` using a generated `*-config.json` (preset/overrides/weapon/actions/directions/id). `shape_profile` selects an authored contour layer; author new layers or head matrices for genuinely new character families. V3 uses 64x64 cells and anchor (32,44); all six actions share that cell/anchor. West mirrors east around x=32; repaint asymmetric gear or world lighting if needed. V2 remains available for fixed 32x32 projects.

```
python "$SKILL_DIR/scripts/make_benchmark_v3.py" --out ./art/combat-benchmark
python "$SKILL_DIR/scripts/combat_rig.py" --preset dune-raider --out ./art/raider
python "$SKILL_DIR/scripts/combat_review.py" ./art/raider/manifest.json --out ./art/raider-review
python "$SKILL_DIR/scripts/beast_combat.py" --out ./art/ironjaw
python "$SKILL_DIR/scripts/audit.py" ./art/ironjaw/manifest.json --source-root "$SKILL_DIR"
python "$SKILL_DIR/scripts/selftest_v3.py"
```

The hound uses a 64x48 profile cell with (32,39) anchor, separate jaw, tail and foreleg movements, and attack/idle/run in east/west directions. It is a creature design pattern, not a universal skeleton. Give each new species its own anatomical design and motion. Do not force quadrupeds to a humanoid rig.

## Review gates

1. **Native body/weapon without VFX:** role silhouette, shape, grip, material and clean pixel clusters. Compare against actual world floor and neighboring actors. If the weapon is obscured, revise pose and overlap, not FX brightness.
2. **Filmstrip:** inspect each phase and both forward and back direction. Require visible anticipation/contact/follow-through. Check actual motion, not just metadata. Inspect body-only silhouette board, weapon-only board, before/after at the same scale, and no-FX vs FX.
3. **Technical:** binary alpha, exact canvas, shared palette, no edge clipping, no missing socket or blade tip, exact layer reconstruction, length tolerance for raster rounding, event placement, unchanged ready/end, deterministic outputs. `combat_review.py` checks the reference clip contract and reports measured reach, angle and visible weapon fraction. The overlap coefficient and visible fraction are investigation aids, never automatic aesthetic approval. For a different weapon/phase contract, extend the tests rather than changing the metadata to fake passing.
4. **Playback and runtime:** play at intended speed with actual camera; inspect at least three cycles, transitions, target reaction and hit timing. Distinguish local generated GIF/filmstrip from actual engine validation. Use a separate vision-capable reviewer if available. Do not fabricate independent review.
5. **Repair:** preserve the before image, record the defect, repair the exact pose/shape and compare at the same scale. Do not increase frame count just to hide poor key poses. Stop after up to three focused attempts or report remaining limits.
