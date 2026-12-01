# 32px pose engine and modular equipment / v2

## What is implemented

`pose_engine.py` renders original 32x32 RGBA sprites for scavenger, crownless knight, and dune oracle. It uses authored local pixel matrices for front/back/profile heads, independent torso/legs/arms/cape/neck/accessory/weapon layers, a stable ground datum `(16,29)`, named sockets, and six explicit pose sequences. West mirrors east, including the socket coordinate; light and asymmetry are mirrored too, so repaint if an art contract requires fixed world-space light. This is a small reference rig, not a skeletal animation library for arbitrary species or handedness. It is designed to be extended with original sources.

| Action | Frames per direction | Loop | Notes |
|---|---:|---|---|
| idle | 4 | yes | breathing / hand shifts / human blink |
| walk | 8 | yes | opposing leg phases and arm motion |
| run | 6 | yes | larger stride, light body movement |
| attack | 6 | no | windup, swing, follow-through, recovery |
| interact | 4 | no | forward hand / contact / release |
| hurt | 3 | no | recoil and recovery |

The attack clip exports `impact_window_start` and `impact_window_end` frame markers; the game must define and test hitboxes and event consumption. Attack is a compact generic tool swing; spell casting, archery, two-handed attacks, dodges, death and large boss motion still need bespoke pose sets. GIFs loop for inspection even when clip metadata is one-shot.

## Usage

```bash
python "$SKILL_DIR/scripts/pose_engine.py" --preset crownless-knight --out art/knight --layers --gifs
python "$SKILL_DIR/scripts/audit.py" art/knight/manifest.json
python "$SKILL_DIR/scripts/pose_engine.py" --preset scavenger-v2 --config "$SKILL_DIR/assets/recipes/moss-warden.json" --id moss-warden --out art/warden --layers
```

The config is either an overrides object or the `{preset,overrides}` record saved by the exporter. Presets do not guarantee visual or gameplay suitability for all combinations. Run audit and review after changing parts. Do not batch until the family is approved.

| Config key | Values |
|---|---|
| head | swept, crown, hood |
| outfit | coat, armor, robe |
| build | light, slim, heavy |
| skin | warm, bone, deep |
| cloth | moss, steel, sand, red, teal, violet |
| accent | red, teal, violet, sand |
| weapon | none, lantern, sword, dagger, axe, staff |
| cape | true / false |
| palette_override | object of existing semantic palette keys to #RRGGBB |
| head_matrices | object keyed south, north, east, each 11 rows of 13 symbols |

Head legend: `. ` skips (literal period, no space); `h,H,J` dark/base/light hair or helmet or hood; `D,S,L` face ramp; `K` ink; `E` accent light; `V` white; `A,a` gold/gold shadow. Make new head clusters explicitly and inspect all orientations. Other parts are defined in Python source; extend the geometry or use the v1 JSON recipe renderer for independent art. The armor example uses a dedicated steel ramp even if sleeve cloth changes. Keep grip and head sockets synchronized with edits.

## Layers and equipment

Export with `--layers` to obtain separate, full untrimmed layer sheets per clip and direction. `layer_order` in clip JSON is bottom-to-top. It includes a derived `ink` layer. All sheet frames use the same 32px rectangles and socket positions as the composite. The audit reconstructs the full sheet and compares premultiplied RGBA bytes. This proves exported layers recompose the approved original, **not** that arbitrary layer substitutions are valid. For modular gear swaps, rerender from a new config (recompute outline and hand/weapon alignment); do not swap the existing derived ink sheet between combinations. A real runtime equip-layer renderer should rebuild outlines and validate occlusion order for each pose.

The weapon tip has a fixed authored reach for each weapon across its poses, projected onto integer pixels. Do not shrink it near canvas bounds; adjust pose or choose a larger *animation canvas* without increasing actor scale. Inspect contact at frame 3 and recovery at frame 5. `hand_main`, `hand_off`, `head`, `back`, `effect_origin` are positions, not colliders. The rig has no engine hitboxes or verified Phaser adapter. For long weapons and actions where 32px is too cramped, use a larger fixed canvas with the same visual character height, preserving anchors. Distinguish animation canvas from visible sprite resolution.

## Design extension

1. Pick primary masses: headgear, shoulder width, torso hem, posture and gear. Compare silhouettes rather than adding more trim.
2. Edit head clusters and torso geometry. Keep pixels intentional; prefer distinct roles over palette-only variants.
3. Build and inspect directional rest poses, then action extremes, then transitions. Align sockets to actual joints/grip.
4. Render all required frames, including equipment combinations actually shipping. Reject out-of-bounds pixels and missing clips. Use the shipped tests as examples, not proof for new combinations.
5. Inspect 1x, on game backgrounds and playback; use `review_board.py` for evidence. Test actual game integration when available.
