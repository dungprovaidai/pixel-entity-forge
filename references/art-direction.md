# Art direction: make pixel art beautiful on purpose

## Establish the look before drawing

Extract shape, projection, relative scale, palette and light from approved images. Prefer original reference shapes over copying another game's pixels. If no art bible exists, default to an outlined storybook adventure style: compact chibi humanoids, distinct silhouettes, upper-left lighting, restrained earthy materials with one saturated identity accent, 1-pixel near-black ink at 16–32px, transparent background, nearest-neighbor at integer zoom. At 64px+ vary contour weight selectively; do not simply enlarge 1px sprite clusters or use a smooth vector drawing disguised as pixel art. Preserve native detail density.

Suggested sizes are not universal: tiny creature 16x16; humanoid 32x32 with visible height around 24–27px; medium enemy 32–64; boss 64–256 or exact project size; item icon 16/24/32. Use exact dimensions from the brief. Larger effects/equipment can occupy a separate frame. Match world pixel scale and visible size rather than canvas size alone.

Define a semantic style contract: camera, native tile and actor sizes, visible heights, anchor, outline, alpha policy, light, palette/ramp names, material rules, effect policy, source reference, revision. Save these before delegation. `assets/palette.json` is a 32-swatch default library; use around 8–16 visible colors for small humanoids, fewer for tiny creatures, more only when the form demands it. Shared palette does not mean every sprite uses every color. Keep one or two-pixel contrast details intentional.

## Construction order

1. Thumbnail silhouettes. Read the role in a black silhouette: helmet/crest, hat or hood, weapon, posture, broad vs narrow body, wings, tail. If two types read the same, reshape before recoloring. Prefer a big primary mass, medium secondary mass and small focal accessory. Deliberately use negative space around limbs and equipment.
2. Value masses. Draw with 3–5 flat values first. Head/face and hands should not disappear into dark clothing. Keep important shape edges readable on the actual floor. Use a dominant material, supporting material and accent; avoid all regions equally saturated.
3. Color and material. Group pixels into deliberate clusters. Metal: narrow high-contrast edges and dark planes; leather: warm, broad highlights; cloth: large folds; fur: limited jagged silhouette, no all-over speckles; gemstone: faceted planes and one bright accent; bone: warm off-white and cool shadow. Hue-shift shadows where useful, not mechanically.
4. Ink. A 1px dark outer contour is a good default for a 32px sprite. Keep clear internal separation where body parts overlap; do not outline every single shape with heavy black. An alpha-mask dilation creates an outer line but can fill tiny holes, thicken corners or join separate items; clean these manually. Keep enough padding for both ink and animation. Never add a second outline automatically to already outlined sprites.
5. Polish. Place eyes and one focal glint last. Use controlled pixel stair-steps. Avoid banding, accidental tangencies, isolated single-pixel noise, inconsistent light, equal-width parallel shadows, blur and fake gradients. Inspect actual 1x output, not just giant previews.

## Candidate evaluation

Show three candidates on identical backgrounds with identical scale when changing art direction. Assess silhouette, proportion, material, palette, role expression, game readability and style match. A strong silhouette with good contrast beats extra decoration. If a design looks generic, change silhouette, stance, hair or accessory rather than add more noise. If it looks flat, adjust large value planes, not every pixel. If a face looks wrong, fix eye positions and face boundary before hair highlights. Repaint awkward diagonals by hand. Use before/after previews and preserve the best version.

## Default style example

`assets/anchors/scavenger.png` is the original previously approved minimal style direction. Inspect its head/body ratio, cape, red scarf, separated limbs, gold lantern and dark edge. `assets/benchmark/contact-sheet.png` demonstrates matching visual language across different roles, creature silhouettes and weapon materials. The samples are authored examples, not a guarantee that a generic generator will produce good art automatically.
