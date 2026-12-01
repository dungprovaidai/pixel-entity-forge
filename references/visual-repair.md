# Evidence-driven visual repair lab

Use these tools to support human or vision-model judgment. None of them assesses beauty, learns a model, or generates design decisions automatically.

## Reference stats and a visual baseline

```bash
python "$SKILL_DIR/scripts/reference_stats.py" approved.png --out art/reference-review
python "$SKILL_DIR/scripts/review_board.py" art/runtime/manifest.json --asset hero --clip walk --direction east --out art/reviews/hero-east
```

Reference stats: native dimensions, opaque bounds, visible pixel count, palette histogram, silhouette board. Inspect original art and write the actual projection, body proportion, color/material ramps, outline thickness, lighting and allowed variations in the project art bible. A color histogram cannot determine perspective or style. Keep asset licenses/provenance and never copy reference pixels without rights.

Review board: transparent sprite over two contrasting backgrounds, true 1x panel, silhouettes, filmstrip(s), per-frame bounds, palette counts, hashes and changed pixel counts. Optional `--clip` and `--direction` select an action. Frame differences are signals for review, not a quality score. A large difference might be a deliberate strike; a tiny difference might be breathing. Use actual playback for timing.

## Local pixel-cluster edits

Use `cluster_edit.py` on native RGBA PNGs when an exact edit is easier than rewriting a whole geometry function. It accepts version-1 JSON with exact `[width,height]`, `patches`, optional expected `source_rgba_sha256`. Each patch has `origin:[x,y]`, rectangular `rows`, and `legend`. `.` keeps the original pixel, `-` erases, other symbols write the specified #RRGGBB color. Edits outside canvas fail. The original PNG is not overwritten. Save the base source, patch JSON and resulting output. Output also includes the actual source hash and a before/after/diff comparison.

```bash
python "$SKILL_DIR/scripts/cluster_edit.py" "$SKILL_DIR/assets/benchmark-v2/crownless-knight.png" "$SKILL_DIR/assets/recipes/crown-accent-patch.json" --out art/repairs/knight.png
```

Use the tool to correct a jaw contour, hair highlight, sword bevel, outline corner or equipment tangency. This operation is an explicit pixel edit, not an automatic beautifier. Propagate changes to the actual head matrix, layer source or animation poses for production; do not patch one still and leave every animation inconsistent. Re-audit palette/alpha and recreate the actual sheets.

## Critic contract

Compare the same asset size, background, pose and zoom. For new families, inspect three distinct silhouettes. For each candidate write: observed defect (exact region/frame), effect at gameplay size, repair hypothesis, source change, before/after evidence and remaining defect. Use the game's visual rubric; separate technical pass from subjective evaluation. Stop after at most three repair passes unless authorized otherwise. If no image viewing is available, mark visual review pending and ask a vision-capable reviewer or owner to inspect. Do not invent a critic model or score.

Test new models/skill effectiveness with matched A/B tasks: same input, model, token/time budget and asset brief, skill off vs skill on. Randomize sample order for a human/vision reviewer, grade silhouette, anatomy, palette/material, pose and usability; compare technical failures and editing time separately. Do not claim a measured improvement without actually running both conditions.
