#!/usr/bin/env python3
"""Build evidence boards from rendered sprites, not from mock images."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw
import keypose_lab as k
import grip_rig as old
from combat_rig import composite
from pixelkit import pixel_preview

def ground(im,scale=3):
    b=Image.new('RGBA',k.SIZE,'#49565c');d=ImageDraw.Draw(b)
    y=k.ANCHOR[1]+1;d.rectangle((0,y,k.SIZE[0]-1,k.SIZE[1]-1),fill='#3c484d');d.line((0,y,k.SIZE[0]-1,y),fill='#68706b');d.ellipse((k.ANCHOR[0]-13,y,k.ANCHOR[0]+17,y+3),fill='#2e393e');b.alpha_composite(im)
    return b.resize((b.width*scale,b.height*scale),Image.Resampling.NEAREST).convert('RGB')

def create(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);k.board(out)
    names=('ready','windup','strike','follow');oldidx=(0,2,3,4)
    board=Image.new('RGB',(4*240,2*250+32),'#202a31');d=ImageDraw.Draw(board)
    d.text((9,7),'SAME NATIVE PIXEL SCALE / GREAT SWORD / NO EFFECTS',fill='#e8e9df')
    for row in range(2):
        y=30+250*row;d.text((8,y),['V3.1 / legacy body and grip','V3.2 / new authored side-profile study'][row],fill='#dbded8')
        for j,phase in enumerate(names):
            if row==0:
                src=old.render('greatsword','east','attack',oldidx[j])[0];im=Image.new('RGBA',k.SIZE);im.alpha_composite(src,(k.ANCHOR[0]-old.ANCHOR[0],k.ANCHOR[1]-old.ANCHOR[1]))
            else:im=k.render('greatsword',next(i for i,p in enumerate(k.HEAVY) if p['phase']==phase))[0]
            board.paste(ground(im),(j*240,y+18));d.text((j*240+8,y+235),phase.upper(),fill='#dbded8')
    board.save(out/'compare.png')
    # Compact weaponless silhouette comparison, useful on a small screen.
    board=Image.new('RGB',(4*200,2*184+24),'#202a31');d=ImageDraw.Draw(board);d.text((6,5),'BODY ONLY / REMOVE THE WEAPON TO EXPOSE WEIGHT TRANSFER',fill='white')
    for r,kind in enumerate(('sword','greatsword')):
        for j,phase in enumerate(names):
            i=next(i for i,p in enumerate(k.POSES[kind]) if p['phase']==phase);_,layers,_=k.render(kind,i);a=composite([im for n,im in layers if n!='weapon'],k.SIZE);sil=Image.new('RGBA',k.SIZE,'#20252b');sil.putalpha(a.getchannel('A'))
            # Native scale fixed; crop identical region to focus on body.
            crop=(14,12,64,52);x=j*200;y=24+r*184;board.paste(pixel_preview(sil.crop(crop),4,'#b8bcb2'),(x,y));d.text((x+7,y+163),f'{kind} / {phase}',fill='white')
    board.save(out/'body-silhouettes.png')
    for kind,poses in k.POSES.items():
        fs=[ground(k.render(kind,i)[0],4) for i in range(len(poses))];fs[0].save(out/f'{kind}-ground.gif',save_all=True,append_images=fs[1:],duration=[p['ms'] for p in poses],loop=0,disposal=2,optimize=False)
    # Close-up of actual impact grip, deliberately not drawn annotations over hands.
    board=Image.new('RGB',(640,300),'#202a31');d=ImageDraw.Draw(board)
    for j,kind in enumerate(k.POSES):
        i=next(i for i,p in enumerate(k.POSES[kind]) if p['phase']=='strike');im,_,m=k.render(kind,i);x=j*320;gx,gy=m['grip'];crop=(gx-16,gy-13,gx+24,gy+17);d.text((x+8,6),f'{kind.upper()} / STRIKE',fill='white');board.paste(pixel_preview(im.crop(crop),8,'#707e7d'),(x,28));d.text((x+8,277),f'{m["hands"]} HAND(S) / 8X NATIVE PIXELS',fill='white')
    board.save(out/'grip-zoom.png')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);create(a.parse_args().out)
