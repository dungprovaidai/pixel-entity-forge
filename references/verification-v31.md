# V3.1 grip repair verification

## Reproduced defects
The legacy V3 sword guard is drawn at axial coordinates 0..2, which overlap the main hand at 0. Elbows are placed by midpoint interpolation, so projected bone lengths vary as the grip moves. The legacy off-hand does not hold the greatsword or spear handle. Side torso reuses the front breastplate, and the sword may appear in front of the rear torso. Reviewed the supplied original V3 comparison and source, and compared against the new filmstrip.

## Verified in this environment
- All 25 unittest cases passed (5 V1, 8 V2, 7 V3, 5 V3.1).
- 720 pose samples: 3 body presets, 3 weapon types, 4 directions and 20 frames each. Native 64x64 canvas; body pixel scale unchanged. Both bone segments meet the declared projected tolerance, all active grip centers touch actual handle pixels, guard is excluded from the hands, reach is stable within raster tolerance, no clipping, binary alpha, exact layer recomposition.
- Exported benchmark: 240 frames in 36 sheets, 3 audited catalogs, zero audit errors. 36 repeated-frame warnings (ready/return and holds; not a claim of unique animation). New export test also reconstructs all 80 frames of a greatsword export from actual layer sheets using dynamic order.
- Visual self-review of actual east and direction filmstrips, side-by-side comparison and magnified grip detail. Adjusted windup after initial draft crossed the face; changed rear-view occlusion. No independent art reviewer.
- No VFX on purpose: grip and stance must stand without effects. No live engine/game or OpenCode VPS test, no continuous playback observation, no third-party backend execution. GIF files are generated previews, not recorded gameplay. Art quality and actual motion timing are not objectively certified.

## Limitations
Reference character is still rather rigid; two-handed greatsword and one-handed sword share base strike pose timing, and limb bending is a 2D approximation, not physically simulated biomechanics. West mirrors east, so true handedness is not preserved across facing changes. The new rig covers only sword, greatsword and spear with idle/walk/attack. Other actions, axe, bow, staff, dagger and monsters remain in the legacy tools or require new authored poses. Existing V3 outputs remain for compatibility. Dynamic layer order needs an adapter if a runtime composites layers live; final PNG sheets require no dynamic compositing. The new guard and contact checks do not guarantee visible or attractive grip in every occluded pose.
