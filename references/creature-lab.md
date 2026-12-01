# Creature and equipment design laboratory

`creature_lab.py` generates three distinct original monster types, rather than reusing a humanoid rig, and a three-tier weapon family. Run:

```bash
python "$SKILL_DIR/scripts/creature_lab.py" --out art/creature-lab
python "$SKILL_DIR/scripts/audit.py" art/creature-lab/manifest.json --source-root "$SKILL_DIR"
```

| Benchmark | Canvas | Motion |
|---|---|---|
| Ember mimic | 32x32 | 6-frame idle; 8-frame opening/attack |
| Mossback scarab | 32x32 | 8-frame walk with moving segmented legs |
| Bonehound | 48x32 | 6-frame idle; 8-frame run |
| Broken iron | 32x32 | static inventory icon with visibly broken blade |
| Tempered steel | 32x32 | static longer forged blade and brass guard |
| Crownfall relic | 32x32 | static notched relic blade, shaped guard, teal accent |

Creature clips are profile-oriented examples, not four-direction production enemies. Implement remaining directions and attack/hurt/death as required. The v1 dragon, rat, slime and bat remain in the package. The weapon icons are not equippable layer textures: author held variants relative to a grip, keep item identity recognizable, and test animation contact separately.

## Design by anatomy

- Quadruped: use head, neck, shoulder, rib cage, pelvis, tail and separately posed near/far feet. Maintain a ground datum and distinguish walking from running using stride, not whole-body translation.
- Arthropod: draw dorsal shell planes first, then joints and legs with clear contact. Use segment colors and localized highlights instead of mottled noise.
- Mimic: preserve chest base and material clues, animate the hinge and negative space of the mouth, expose teeth only in open states. Make an attack tell readable before impact.
- Boss: design a distinct contour and weak-point shapes; build key poses before detailed scales. Choose native canvas from game requirements, honor exact dimensions, and separate VFX from base art. A large canvas is not inherently better art.

## Weapon progression

Define role and silhouette at native inventory scale first. Preserve family motifs but change structural shape with upgrades (broken edge -> tempered long edge -> notched relic with signature guard). Use distinct metal bevel planes, wood/leather handle, and only one important rarity accent. Avoid merely swapping the blade color or adding arbitrary sparkle. Test icons at 1x, 4x and in a real inventory panel. If tiers cannot be identified in silhouette, revise primary shape before adding effects.
