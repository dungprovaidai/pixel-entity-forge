# Equipment: weapon, armor and icon families

## Make type clear at a glance

Set the icon canvas, orientation, padding and comparable scale first. A 24x24 inventory icon can depict a long sword at a diagonal, but the actual equipped sprite may have a different canvas and grip. Keep separate exports linked by item ID. Do not use the inventory icon as a combat weapon if scale/orientation is unsuitable.

Choose distinctive mass ratios: sword long straight blade and crossguard; dagger short blade and proportionally visible grip; axe heavy broad blade with an unambiguous shaft; spear slim long shaft and leaf tip; mace blunt head; bow open curved silhouette and string; staff long shaft and focal crystal; shield broad protective face. Verify at native inventory size: if dagger looks like sword, shorten the blade/change width or guard, not just palette. Use clear negative space. Draw materials as purposeful planes: steel edge highlight and shaded bevel, wood dark grain and a broad warm streak, leather muted strap, gold few bright pixels, gem sharp facets. Avoid overbright border and random glitter. Rarity can be a UI frame or separate accent, not a reason to make every item glow.

## Equipped assets

Define `grip_px`, `tip_px`, `guard_px`, `attachment` and optional collision/hitbox independent of image. Pose weapons using integer coordinates or hand-authored key orientations (e.g. north, NE, E, SE, S, SW, W, NW); avoid arbitrary smooth rotation at render scale. Raster rotations can damage a tiny silhouette; inspect and repaint each required orientation. Store the per-frame character hand socket and weapon grip so the two coincide. Preserve correct handedness and front/back ordering. Split equip layers when hand occlusion matters.

For armor variants keep a common underlying body rig but author silhouettes, shoulder/helmet mass, cloth layering and material ramps separately. Verify motion does not reveal unintended naked pixels or clip. Change structural silhouettes across tiers before adding excessive decoration. Do not count palette swaps as new models.

## Working examples

The benchmark contains sword, dagger, axe, staff, bow, shield at 24x24 with black outer ink. The sample JSON `assets/recipes/gemblade.json` demonstrates editable layers and pixel matrix operations. Its anchor is illustrative; define actual equipped grip/pose metadata per game. The benchmark icons are not a complete library of held-item sprites, attack frames or weapon sockets.

## V3 shared weapon geometry

Use `scripts/combat_rig.py` for the grip-space reference recipes. `geometry()` and `icon()` use the same original weapon geometry; preserve reach, tip, grip and material landmarks through rotation. Icons are 40x40 reference canvases. If the project uses smaller item slots, author a deliberate readable variant or crop/pad as specified rather than silently rescaling the source. See `references/combat-readability.md`.
