# Characters: readable anatomy and reusable equipment

## Native design

For 32x32 characters, establish ground anchor and margins before art. Default to an oversized but not enormous head, compact torso, separate feet and arm masses. Pick a clear personality and occupation. Example scavenger: tousled hair + scarf + satchel + lantern; knight: hard helmet + angular shoulder armor + shield; mage: hood + long robe + gem-tipped staff. These are silhouette choices, not palette swaps.

Draw a front/three-quarter reference pose. Reserve 1–3 pixels of motion room beyond the intended visible sprite. Inspect face: eye line, direction, nose and brow should communicate intent; avoid identical facial features for every character. A 16x16 sprite may need only one eye pixel per visible eye, simple tunic and boot shapes. For 32x32 use a few well-defined color clusters and an accent, not realistic anatomy or rendered textures. Give the player the strongest readable silhouette; NPCs retain the same shared scale but use meaningful body proportions and gear.

## Layered architecture (LPC-inspired, original art)

Use separate layers with a common untrimmed canvas and coordinate system. Typical south-facing order:

1. Back equipment, cape/hair behind torso.
2. Far limbs and legs.
3. Body, base clothing, armor.
4. Head, face, hair, headgear.
5. Near arms and hands.
6. Held items, near accessories and appropriate foreground portions.
7. Final outer ink and selectively authored internal edges.

Change draw order per direction and pose; a shield may cover an arm, a cape should hide the rear body, a hand should partially occlude a grip. Do not force one layer order on all directions. Add a consistent named skeleton/socket set: `foot_anchor`, `hand_main`, `hand_off`, `head`, `back`, `effect_origin`. Each animation frame stores integer positions. Keep equipment authored relative to grip socket, not bounding box center. Split weapons into behind-hand/front-hand portions when needed.

Author hair silhouettes, body types, helmet/hoods, outfit shapes, equipment and palette maps as independent but compatible sets. Keep constrained combinations: hat can hide upper hair; robe may cover legs but movement still changes silhouette; a large shield cannot always fit a tiny base canvas. Repaint left/right if asymmetry or lighting requires it. Mirroring is acceptable only if direction, socket and visual asymmetry remain correct; do not mirror text or handedness accidentally.

## Build and review

Start with [pose-rig.md](pose-rig.md) and `scripts/pose_engine.py` for the v2 four-direction layered reference rig. Use `scripts/make_benchmark.py` for the retained v1 south-facing humanoid examples, and `assets/anchors/layered_character_reference.js` for an earlier original 4-direction architecture example. The JS example is an optional reference, not a verified new production rig; inspect its mirroring, action quality and clipping before adapting. It is not a dependency of the Python tools. The old `scavenger_source.py` example writes adjacent files; copy it to a scratch directory before running. Keep final recipes in the project repository.

Draw one character with three silhouette options. Inspect in actual gameplay, then animate. Make at least a front, back, side comparison when the game requires directional movement. For batch NPCs, use a restricted seed to select compatible layers and palettes; author structurally new families for roles. Recolors are variants, not distinct designs. Use approved source templates as starting points, not an excuse to produce identical faces.
