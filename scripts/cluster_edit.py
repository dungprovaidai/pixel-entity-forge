#!/usr/bin/env python3
"""Apply explicit, reversible-by-source pixel patch operations to native art.
'.' means keep existing pixels; '-' erases; other symbols map to #RRGGBB.
No image generation, no resizing or automatic art grading.
"""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw
from pixelkit import rgba,pixel_preview

def edit(im,recipe):
    if recipe.get('schema_version')!=1 or im.mode!='RGBA':raise ValueError('Expected schema version 1 and RGBA')
    if list(im.size)!=recipe['size']:raise ValueError('Source dimensions mismatch')
    if 'source_rgba_sha256' in recipe and hashlib.sha256(im.tobytes()).hexdigest()!=recipe['source_rgba_sha256']:raise ValueError('Source hash mismatch')
    if any(a not in (0,255) for a in im.getchannel('A').getdata()):raise ValueError('Source has nonbinary alpha')
    out=im.copy();w,h=out.size
    for patch in recipe['patches']:
        x,y=patch['origin'];rows=patch['rows'];legend=patch.get('legend',{})
        if any(type(v)!=int for v in (x,y)) or not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows):raise ValueError('Invalid patch matrix')
        if x<0 or y<0 or x+len(rows[0])>w or y+len(rows)>h:raise ValueError('Patch would clip')
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='.':continue
                out.putpixel((x+i,y+j),(0,0,0,0) if c=='-' else rgba(legend[c]))
    return out

def comparison(before,after,scale=5):
    w,h=before.size;out=Image.new('RGB',(w*scale*3+24,h*scale+42),'#242936');d=ImageDraw.Draw(out)
    changed=Image.new('RGBA',before.size);changed_pixels=0
    for y in range(h):
        for x in range(w):
            if before.getpixel((x,y))!=after.getpixel((x,y)):
                changed.putpixel((x,y),(255,187,82,255));changed_pixels+=1
            else:
                p=after.getpixel((x,y));changed.putpixel((x,y),(58,66,69,255) if p[3] else (0,0,0,0))
    for i,(title,im) in enumerate([('BEFORE',before),('AFTER',after),('CHANGED PIXELS',changed)]):
        x=6+i*(w*scale+6);d.text((x,8),title,fill='white');out.paste(pixel_preview(im,scale,'#68766b'),(x,23))
    return out,changed_pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('recipe',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    before=Image.open(a.source).convert('RGBA');recipe=json.loads(a.recipe.read_text());after=edit(before,recipe)
    if a.source.resolve()==a.out.resolve():raise ValueError('Do not overwrite the source; use a new output path')
    a.out.parent.mkdir(parents=True,exist_ok=True);after.save(a.out);board,n=comparison(before,after);board.save(a.out.with_name(a.out.stem+'-comparison.png'))
    recipe['source_rgba_sha256']=hashlib.sha256(before.tobytes()).hexdigest();recipe['changed_pixels']=n;a.out.with_suffix('.patch.json').write_text(json.dumps(recipe,indent=2)+'\n');print(f'Changed {n} native pixels')
if __name__=='__main__':main()
