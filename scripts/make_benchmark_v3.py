#!/usr/bin/env python3
"""Render original v3 combat benchmark and same-scale comparison to preserved v2."""
import argparse,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw
import combat_rig as rig
from pose_engine import config_from, render as render_v2, ACTIONS as OLD_ACTIONS
from pixelkit import write_gif,pixel_preview
from combat_review import review,mask
ROOT=Path(__file__).resolve().parents[1]

def generate(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);assets=[]
    for name,(p,c,w) in rig.PRESETS.items():
        assets.append(rig.export(p,c,w,out,name))
    (out/'manifest.json').write_text(json.dumps({'schema_version':1,'alpha_policy':'binary','style':'outlined-adventure-v3','palette':sorted(set(rig.PALETTE.values())),'assets':assets},indent=2)+'\n')
    for kind in rig.WEAPONS:rig.icon(kind).save(out/f'icon-{kind}.png')
    # Preview actual attacks and silhouettes using identical scale and anchor.
    cfg=rig.combat_config('crownless-knight',{'shape_profile':'bulwark'});old=config_from('crownless-knight',{});old_frames=[]
    for i in range(len(OLD_ACTIONS['attack'][0])):old_frames.append(rig.body_layer(render_v2(old,'attack','east',i)[0]))
    frames,fx,ds=rig.build_clip(cfg,'greatsword','east','attack');new=[f[0] for f in frames];withfx=[rig.composite([v,b]) for b,v in zip(new,fx)]
    bg='#4b5658';scale=3;cell=192
    board=Image.new('RGB',(cell*6,cell*2+52),'#293438');d=ImageDraw.Draw(board)
    d.text((10,8),'V2  /  32px action frame   /   7px blade reach',fill='#d5e1dc')
    for j,im in enumerate(old_frames):board.paste(pixel_preview(im,scale,bg),(j*cell,25))
    d.text((10,cell+34),'V3  /  64px action frame   /   19px greatsword reach   /   same actor scale',fill='#d5e1dc')
    for j,i in enumerate([0,1,2,3,4,5]):board.paste(pixel_preview(withfx[i],scale,bg),(j*cell,cell+52))
    board.save(out/'before-after.png')
    # Eight phases, including base actor (no effects) and silhouette.
    board=Image.new('RGB',(8*cell,cell*3+45),'#293438');d=ImageDraw.Draw(board)
    for j,(im,base,ph) in enumerate(zip(withfx,new,rig.PHASES)):
        x=j*cell;d.text((x+8,8),f'{j+1:02} {ph} {ds[j]}ms',fill='#f0f3e8');board.paste(pixel_preview(im,scale,bg),(x,25));board.paste(pixel_preview(base,scale,bg),(x,cell+30));board.paste(pixel_preview(mask(base),scale,'#bcbbaa'),(x,2*cell+40))
    board.save(out/'attack-phases.png')
    # Weapon-only contact sheet, no character cover. Native pixel scale, identical palette.
    board=Image.new('RGB',(6*160,190),'#303c41');d=ImageDraw.Draw(board)
    for j,kind in enumerate(rig.WEAPONS):board.paste(pixel_preview(rig.icon(kind),4,bg),(j*160,0));d.text((j*160+8,166),kind,fill='#f0f3e8')
    board.save(out/'weapon-board.png')
    # Compare actual playback at common fixed anchor, on a small stone-floor sample.
    import bisect
    def at(seq,dur,t):
        t=t%sum(dur);return seq[min(len(seq)-1,bisect.bisect_right([sum(dur[:i+1]) for i in range(len(dur))],t))]
    # Synchronize normalized cycle for comparison; caption identifies it as retimed.
    oldds=OLD_ACTIONS['attack'][0];times=list(range(0,sum(ds),30));gif=[]
    for t in times:
        canvas=Image.new('RGBA',(144,74),'#414d50');draw=ImageDraw.Draw(canvas)
        for x in (0,80):
            draw.ellipse((x+17,42,x+47,49),fill='#303b3d');draw.line((x+2,52,x+62,52),fill='#536163')
        canvas.alpha_composite(at(old_frames,oldds,t*sum(oldds)/sum(ds)),(0,0));canvas.alpha_composite(at(withfx,ds,t),(80,0));draw=ImageDraw.Draw(canvas);draw.text((4,57),'V2',fill='#d8e2df');draw.text((84,57),'V3',fill='#d8e2df');gif.append(canvas.resize((576,296),Image.Resampling.NEAREST).convert('RGB'))
    gif[0].save(out/'comparison.gif',save_all=True,append_images=gif[1:],duration=30,loop=0,disposal=2,optimize=False)
    r=review(out/'manifest.json',out/'review');print(r['status'],len(r['clips']),'attack clips');return r
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=generate(a.out);raise SystemExit(r['status']!='PASS')
