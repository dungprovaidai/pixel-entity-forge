# Creatures, enemies and bosses

## Design from gameplay role

Choose the role before visual complexity: skittish rat (low/fast), slime (soft compressible mass), bat (wide light silhouette), tank (broad planted shoulders), caster (upright and visible focus), dragon (large head, wing, claws and tail). Draw two or three candidate silhouette thumbnails. A monster must read as a specific species and threat, not an indistinct colored blob.

At 16x16 prioritize two signature shape features and a strong face or eye. At 32x32 choose anatomy and distinct material planes; make fur, hide, bone, scales, membrane and armor read differently. At 64x64 and above create primary masses and overlapping anatomy first; add scale rows, claws or spines selectively. A dragon's head, neck, wing joints, rear haunch, tail and claws should have spatial logic. Use negative space between horn and wing, and readable eyes/facial posture. For a 246x256 boss draw native geometry at the requested dimensions, not a stretched 64px asset. Preserve near-black silhouette where the style demands it, with selectively varied internal contour.

## Motion and threat readability

- Grounded beasts: planted paw contact, body weight shifts, tail follow-through, distinct lifted legs. Use contact → passing → contact for locomotion.
- Slime: compress wide against the floor, stretch up, recover; base stays anchored. Preserve mass approximately; eyes travel with body.
- Flying enemy: animate actual wing articulation at joints, use stable flight/ground shadow anchor; do not simply bob a stiff sprite. Separate airborne collision from sprite bounds.
- Skeleton or armor: angular joint motion, controlled highlights, stable weapon grip.
- Boss: readable idle, telegraphed anticipation, attack, impact/recovery, hurt and death as required. Build unique key poses first. For fire breath, spell and large attacks, separate flame/projectile/effect layer and telegraph from core body. Do not increase detail until pose and gameplay read clearly.

Use distinct silhouettes and at least one material/color cue for species; rare variants may add or replace a structural feature instead of just recolor. Telegraph direction and timing with posture, not color alone. Keep hitboxes/footprints independent of alpha outline and effect pixels.

## Example library

Run the benchmark for an actual animated slime, bat, rat (32x32 each) and resting dragon (64x64, 8-frame idle sequence). The dragon is an original prior demo recipe. These are idle/reference clips only, not combat-ready full enemy sets. Use them to inspect shape hierarchy, material and motion, then author the additional directional and attack poses the game requires.
