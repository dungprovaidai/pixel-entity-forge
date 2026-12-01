# CPU-only asset pipeline and formats

## Install and run

Python 3.10+ and Pillow 9.1+ are required. Inspect installed Python/Pillow before using. Prefer a project virtual environment; do not require admin permissions. If missing, create `.venv` in the project and install Pillow after owner authorization according to project dependency policy. Pin the resolved version in the project lockfile. No image API, GPU, Node or network access is required to run the Python pipeline after dependency setup. Resolve `SKILL_DIR` to the actual loaded skill directory; run from any cwd. Never write custom assets into the shared installed skill.

```bash
python -c 'import PIL; print(PIL.__version__)'
python "$SKILL_DIR/scripts/selftest.py"
python "$SKILL_DIR/scripts/make_benchmark.py" --out art/benchmark
python "$SKILL_DIR/scripts/audit.py" art/benchmark/manifest.json --source-root "$SKILL_DIR" --report art/benchmark/qa.json
python "$SKILL_DIR/scripts/render_recipe.py" "$SKILL_DIR/assets/recipes/gemblade.json" --out art/gemblade
python "$SKILL_DIR/scripts/audit.py" art/gemblade/manifest.json --report art/gemblade/qa.json
```

To generate new assets, use the declarative recipe route for simple shape/layer work or copy/import the Python library for complex custom poses and procedural families. Do not blindly use an existing template for every asset. If implementing in a different language, preserve the native raster contract and test that backend. For original reference code, see `scripts/make_benchmark.py`, `scripts/dragon_example.py`, `assets/anchors/`.

## v2 tools

The v1 APIs and recipe schema remain supported. Read [pose-rig.md](pose-rig.md), [creature-lab.md](creature-lab.md) and [visual-repair.md](visual-repair.md) for the new executable rig, creature/equipment examples and repair tools. `make_benchmark_v2.py` builds the expanded benchmark; `selftest_v2.py` exercises its positive and negative cases. `audit.py` additionally validates optional `required_clips`, `events`, and `layer_order` (exact full-sheet recomposition).

## Python API

`pixelkit.PixelCanvas((w,h), palette)` where palette maps names to `#RRGGBB`. Size 1–1024 on each axis. All coordinates integer; `rect((x0,y0,x1,y1),color,edge=None)` inclusive; `poly([(x,y),...],color,edge=None)`; `line(points,color,width=1)`; `dot(x,y,color)`; `matrix(rows,legend,origin=(0,0))` where `.` skips pixels; `layer()` returns blank matching canvas; `composite(layer,offset=(0,0))` checks visible bounds; `flip()` returns horizontal copy; `outline(key='ink',thickness=1,mode='square'|'cross')` expands alpha outside visible pixels and preserves color, checks padding (note wide lines still need visual clipping checks); `save(path)`. Use separate layers before compositing. `pixel_preview(im,scale,background)` uses nearest-neighbor. `write_sheet(frames,path,durations,cols,anchor,loop,clip_id,direction,sockets)` writes native PNG plus JSON; `write_gif(...)` creates looping enlarged preview. Read actual function signatures for defaults. No automatic aesthetic decisions.

```python
from pixelkit import PixelCanvas
p={'ink':'#191722','wood':'#84553f','light':'#c38a55'}
a=PixelCanvas((16,16),p)
a.poly([(3,11),(10,4),(12,6),(5,13)],'wood')
a.line([(4,11),(10,5)],'light')
a.outline().save('example.png')
```

Use `PYTHONPATH` pointing to the skill scripts directory or copy `pixelkit.py` into a project-owned tool directory (record source revision). Preserve source code alongside production assets; don't merely keep flattened PNGs.

## Declarative recipe schema (v1)

The render tool reads JSON only (no eval, no network). Inspect `assets/recipes/gemblade.json` for a complete example. Required: `schema_version:1`, `id` lowercase alphanumeric/hyphen/underscore, `kind` (`character`, `monster`, `boss`, `equipment`, `prop`), `size:[w,h]`, `anchor_px:[x,y]`, `palette:{name:'#RRGGBB'}`, `layers:[{id,ops:[...]}]`. Optional `style`, `outline:{color,thickness,mode}`, `pose` (default layers in order), `clips`. All coordinates native integer. Operations:

| op | fields |
|---|---|
| rect | box [x0,y0,x1,y1], color, optional edge |
| poly | points [[x,y],...], color, optional edge |
| line | points, color, optional width |
| dot | at [x,y], color |
| matrix | rows, legend character-to-color-name, optional origin |

`pose` is an ordered array of layer IDs or placement objects `{ "layer":"body", "offset":[0,-1], "flip_x":false }`. Flipping applies to the complete layer canvas; adjust socket positions explicitly. Complex articulation should use new key-pose layers or Python functions rather than translation-only animation. Clips use `{ "id":"walk", "direction":"south", "loop":true, "frames":[{"pose":["body","leg-a"],"duration_ms":100,"sockets_px":{"hand":[12,15]}}, ...] }`. Provide two or more frames; one-shot `loop:false` is stored in metadata while GIF loops for visual inspection. Render one recipe into a dedicated output directory; it writes manifest, copied recipe, sprite, preview and any sheets/GIFs. Don't overwrite another asset's manifest. If using the same output again, only files for that recipe are replaced; remove stale files after review.

## Engine-neutral audit manifest v1

```json
{
  "schema_version": 1,
  "style": "outlined-adventure-v1",
  "alpha_policy": "binary",
  "palette": ["#191722", "#e4aa78"],
  "assets": [{"id":"hero","kind":"character","file":"hero.png","size":[32,32],"anchor_px":[16,29],"source":"source/hero.py","clips":["hero-idle.json"]}]
}
```

All file paths are relative to manifest parent. `source` paths are relative to `--source-root` if provided; otherwise manifest directory. Preserve files within declared roots. Optional per-asset `palette` list and `allow_edge:true` for an intentional border touch. A border warning is not proof of clipping; inspect. Clip JSON emitted by `write_sheet` includes `schema_version`, `clip_id`, `direction`, `image`, `frame_size`, `anchor_px`, `loop`, `frames:[{rect:[x,y,w,h],duration_ms,sockets_px?}]`. The audit checks image type, size, alpha, allowed colors, blank sprites, source existence, rectangles, frame count/size, duration, anchors, sockets and duplicate-looking frames; it does not check art quality, game integration, semantic sockets or gameplay collisions. The palette in a manifest can be a shared library; actual visible count is reported by asset. This is not a native engine format. Convert/test as necessary.

## Recommended project structure

```
art/style.json
art/golden/
art/source/<asset-id>.py or .json
art/runtime/<asset-id>.png
art/runtime/<asset-id>-<clip>-<direction>.png + .json
art/previews/
art/manifest.json
art/qa/
```

Record authoring method, tool versions, seed if any, source path and applicable licenses. Keep manual edits reproducible by committing them or their recipes. Use Git worktree ownership per asset family. Do not run third-party installers unreviewed; only use optional tools verified for actual needs.
