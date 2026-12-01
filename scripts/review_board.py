#!/usr/bin/env python3
"""Build actual visual evidence for review; pixel metrics are not beauty scores."""
import argparse,json,hashlib,math
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw
from pixelkit import pixel_preview


def analyze(im):
    im=im.convert('RGBA');colors=Counter(p[:3] for p in im.getdata() if p[3]);bounds=im.getbbox()
    return {'size':list(im.size),'bounds_px':list(bounds) if bounds else None,'visible_pixels':sum(colors.values()),'colors':[{'hex':'#'+bytes(rgb).hex(),'pixels':n} for rgb,n in colors.most_common()],'binary_alpha':all(a in (0,255) for a in im.getchannel('A').getdata())}

def silhouette(im):
    mask=im.getchannel('A');out=Image.new('RGBA',im.size,'#191722');out.putalpha(mask);return out

def board(images,out,scale=4,columns=4,backgrounds=('#69786c','#c0bbae')):
    if not images:raise ValueError('No images to review')
    w=max(i.width for _,i in images);h=max(i.height for _,i in images);cw=w*scale+20;ch=h*scale+30
    rows=math.ceil(len(images)/columns);canvas=Image.new('RGB',(columns*cw+12,rows*ch+12),'#242936');d=ImageDraw.Draw(canvas)
    for i,(label,im) in enumerate(images):
        x=6+i%columns*cw;y=6+i//columns*ch;d.rectangle((x,y,x+cw-8,y+ch-26),fill=backgrounds[i%len(backgrounds)])
        up=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST);canvas.paste(up,(x+(cw-8-up.width)//2,y+(ch-26-up.height)//2),up);d.text((x+(cw-8)//2,y+ch-15),label,fill='white',anchor='mm')
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);canvas.save(out)

def review(manifest,asset_id,out,clip=None,direction=None):
    manifest=Path(manifest).resolve();root=manifest.parent;out=Path(out);out.mkdir(parents=True,exist_ok=True)
    def safe(relative):
        p=(root/relative).resolve();p.relative_to(root);return p
    a=next(a for a in json.loads(manifest.read_text())['assets'] if a['id']==asset_id);im=Image.open(safe(a['file'])).convert('RGBA');report={'asset':asset_id,'static':analyze(im),'visual_verdict':'NOT REVIEWED','engine_verdict':'NOT VERIFIED','clips':[]}
    board([('4x / dark',im),('4x / light',im),('silhouette',silhouette(im)),('silhouette',silhouette(im))],out/'silhouette-review.png',scale=4)
    native=Image.new('RGB',(im.width*2+12,im.height+8),'#242936');native.paste(pixel_preview(im,1,'#69786c'),(4,4));native.paste(pixel_preview(im,1,'#c0bbae'),(im.width+8,4));native.save(out/'native-1x.png')
    for cf in a.get('clips',[]):
        meta=json.loads(safe(cf).read_text());act=meta['clip_id'];di=meta['direction']
        if clip and act!=clip or direction and di!=direction:continue
        sh=Image.open(safe((Path(cf).parent/meta['image']).as_posix())).convert('RGBA');frames=[];stats=[];prev=None
        for n,f in enumerate(meta['frames']):
            x,y,w,h=f['rect'];fi=sh.crop((x,y,x+w,y+h));frames.append((f'{n}: {f["duration_ms"]}ms',fi));info=analyze(fi);info['duration_ms']=f['duration_ms'];info['rgba_sha256']=hashlib.sha256(fi.tobytes()).hexdigest()
            info['pixels_changed_from_previous']=None if prev is None else sum(p!=q for p,q in zip(prev.getdata(),fi.getdata()));prev=fi;stats.append(info)
        path=out/f'{act}-{di}-filmstrip.png';board(frames,path,scale=4,columns=min(8,len(frames)))
        report['clips'].append({'action':act,'direction':di,'filmstrip':path.name,'unique_frames':len({s['rgba_sha256'] for s in stats}),'frames':stats})
    (out/'review-data.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--asset',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--clip');p.add_argument('--direction');a=p.parse_args();review(a.manifest,a.asset,a.out,a.clip,a.direction)
