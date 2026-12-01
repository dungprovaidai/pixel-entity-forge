#!/usr/bin/env python3
"""Render JSON-authored integer-pixel layers and optional pose clips. No eval or network."""
import argparse,json,re
from pathlib import Path
from pixelkit import PixelCanvas,write_sheet,write_gif,pixel_preview


def render(recipe,out):
    if recipe.get('schema_version')!=1:raise ValueError('Unsupported recipe version')
    name=recipe['id'];kind=recipe['kind'];size=recipe['size'];pal=recipe['palette'];anchor=recipe['anchor_px']
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,79}',name):raise ValueError('Invalid asset ID')
    layers={}
    for entry in recipe['layers']:
        key=entry['id']
        if key in layers:raise ValueError('Duplicate layer')
        c=PixelCanvas(size,pal)
        for op in entry['ops']:
            k=op['op']
            if k=='rect':c.rect(op['box'],op['color'],op.get('edge'))
            elif k=='poly':c.poly(op['points'],op['color'],op.get('edge'))
            elif k=='line':c.line(op['points'],op['color'],op.get('width',1))
            elif k=='dot':c.dot(*op['at'],op['color'])
            elif k=='matrix':c.matrix(op['rows'],op['legend'],op.get('origin',[0,0]))
            else:raise ValueError(f'Unknown pixel operation {k}')
        layers[key]=c
    def pose(placements):
        c=PixelCanvas(size,pal)
        for pl in placements:
            if isinstance(pl,str):pl={'layer':pl}
            ly=layers[pl['layer']]
            if pl.get('flip_x',False):ly=ly.flip()
            c.composite(ly,pl.get('offset',[0,0]))
        outline=recipe.get('outline')
        if outline:c.outline(outline['color'],outline.get('thickness',1),outline.get('mode','square'))
        return c
    still=pose(recipe.get('pose',list(layers)))
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    still.save(out/f'{name}.png');pixel_preview(still.image,4).save(out/f'{name}-preview.png')
    source=out/'source';source.mkdir(exist_ok=True);(source/'recipe.json').write_text(json.dumps(recipe,indent=2)+'\n')
    record={'id':name,'kind':kind,'size':size,'file':f'{name}.png','anchor_px':anchor,'source':'source/recipe.json','clips':[]}
    names=set()
    for clip in recipe.get('clips',[]):
        action,dir=clip['id'],clip['direction']
        if not all(re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,59}',x) for x in [action,dir]):raise ValueError('Invalid clip ID/direction')
        clipname=f'{name}-{action}-{dir}'
        if clipname in names:raise ValueError('Duplicate clip')
        names.add(clipname)
        frames=[pose(f['pose']) for f in clip['frames']];durations=[f['duration_ms'] for f in clip['frames']]
        sockets=[f.get('sockets_px',{}) for f in clip['frames']]
        sheet=out/f'{clipname}.png';write_sheet(frames,sheet,durations,anchor=anchor,clip_id=action,direction=dir,loop=clip.get('loop',True),sockets=sockets)
        write_gif(frames,out/f'{clipname}.gif',durations,scale=3)
        record['clips'].append(sheet.with_suffix('.json').name)
    manifest={'schema_version':1,'style':recipe.get('style','custom'),'alpha_policy':'binary','palette':sorted(set(pal.values())),'assets':[record]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('recipe',type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    m=render(json.loads(a.recipe.read_text()),a.out);print(f'Rendered {m["assets"][0]["id"]} to {a.out}')
