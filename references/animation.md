# Animation and combat-readability contract

## Plan before generating frames

Record action, directions, frame canvas, ground anchor, semantic hand sockets, approximate duration, loop/one-shot, gameplay event timing, hitbox policy and required transitions. Match the game's actual camera and action system. Frame-count suggestions (not requirements): idle 4, walk 6–8, run 6–8, attack 6–10, interact 4–8, hurt 2–4, death 6–10. A tiny 16x16 sprite may need fewer good poses. A large boss needs more meaningful key poses, not arbitrary duplicate frames. Store exact durations in ms; a still frame can intentionally hold longer instead of duplicating it. The sheet metadata describes runtime playback; GIF is a review loop, not authoritative timing.

## Author real key poses

- Idle: shift breathing mass, hair/scarf movement, occasional blink. Feet remain grounded.
- Walk: contact, down, passing, up, opposite contact. Alternate limbs and preserve planted-foot cues. Slight head/torso motion supports the gait but is not the entire animation. Match perceived stride rate to movement speed.
- Run: lower leaning posture, extended limbs, faster passing, clear contact. Avoid simply speeding the walk loop if silhouette needs change.
- Attack: anticipation (show direction), acceleration, contact/active hit window, follow-through, recovery. Make key frames distinct. Use a separate slash/impact FX layer and event markers for gameplay. Do not derive damage from the frame being visible without a defined event contract.
- Interact/cast: hand reaches the object, clear contact/key pose, short hold, recovery. Particles stay separate from base art.
- Hurt/death: readable recoil or collapse, preserve body size; optional hit flash rendered by runtime; do not shake the whole image randomly.

For top-down four directions, author consistent south, north, east and west. Back view should show a back, not a face rotated/mirrored incorrectly. Make the head and feet direction obvious. Use direction-specific layer order and sockets. Mirror left/right only after checking asymmetry, light, handedness and grip data. Keep untrimmed identical frame dimensions and anchor for every pose. Large weapon/effect sprites may need separate layers/canvases.

## Review method

Export frame strips and GIFs. Inspect first/last frame transition, key poses, at least three playback cycles at intended speed, side-by-side on actual ground. Check for outline flicker, palette flashes, inconsistent body scale, foot sliding, hand/weapon detachment, clothing-layer clipping, duplicated empty frames and accidental drift. A hash warning about repeated poses is not automatically failure: holds and repeated key poses are intentional only when timing supports them. Document reason. Fix concrete defects and repeat tests. If no animated playback available, report review pending; a contact sheet cannot prove animation quality.

## Export

Use `write_sheet` with equal-sized untrimmed frames, per-frame duration, direction, anchor and optional `sockets`. Define gameplay-specific events (hitStart, hitEnd, release, footstep), hitboxes and transitions in separate reviewed runtime metadata. Audit JSON and test in actual game. The helper does not infer animation state machines, events, collision shapes or engine compatibility. For Phaser use the native dimensions and exact rectangles, `pixelArt`/nearest sampling and integer zoom where appropriate; verify actual rendering. Other engines may require an atlas adapter.

## V3 combat-readability upgrade

For unclear weapons or weak strike motion, use `references/combat-readability.md`. Separate action canvas from actor height; do not reduce the blade's reach to force it into a 32px cell. Review no-FX poses first, then time a separate effect to actual blade motion. The v3 benchmark and rig supplement, rather than remove, the fixed-frame v2 path.
