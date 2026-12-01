#!/usr/bin/env python3
"""Original quadruped benchmark. Native pixels, separate jaw/foreleg key poses.
Profile east/west only; no top-down four-direction claim.
"""
import argparse,json
from pathlib import Path
from PIL import Image
from pixelkit import PixelCanvas,write_sheet,write_gif
from combat_rig import PALETTE,PHASES
P={**PALETTE,'fur_dark':'#342c3b','fur':'#62505a','fur_light':'#9e7770','bone_deep':'#847779','bone_mid':'#c3ac8e','bone_hi':'#f2d9a8','jaw':'#873a4b','eye':'#ffb95e'}
SIZE=(64,48);ANCHOR=(32,39)
DURATIONS={'idle':([220,180,220,200],True),'run':([90]*8,True),'attack':([120,100,160,55,80,90,140,130],False)}
# body shift, back rise, head reach, head height, jaw gap, near fore/back foot shifts, tail rise
ATTACK=[(0,0,0,0,0,0,0,0),(-2,2,-2,1,1,-1,0,1),(-4,3,-3,-2,5,-3,0,3),(3,-1,6,-1,7,7,-2,-2),(4,1,6,1,1,8,1,-3),(2,1,3,2,0,5,2,-1),(1,0,1,1,0,2,1,0),(0,0,0,0,0,0,0,0)]
def render(action,i,direction='east'):
    if action not in DURATIONS or not 0<=i<len(DURATIONS[action][0]) or direction not in ('east','west'):raise ValueError('Unsupported clip frame or direction')
    if action=='attack':dx,dy,hx,hy,g,ff,bf,tr=ATTACK[i]
    elif action=='run':
        step=[0,3,5,2,-2,-4,-5,-2][i];dx=0;dy=[0,-1,-2,-1,0,-1,-2,-1][i];hx=0;hy=dy;g=0;ff=step;bf=-step;tr=[0,1,2,1,0,-1,-2,-1][i]
    else:dx=0;dy=[0,0,-1,0][i];hx=0;hy=dy;g=0;ff=0;bf=0;tr=[0,-1,-2,-1][i]
    a=PixelCanvas(SIZE,P);p,l,r,d=a.poly,a.line,a.rect,a.dot
    # Tail has a thick-to-thin silhouette and anchored base.
    p([(22+dx,23+dy),(15,23+tr),(9,20+tr),(5,13+tr),(10,16+tr),(15,18+tr),(22+dx,19+dy)],'fur_dark')
    l([(8,16+tr),(13,20+tr),(20+dx,21+dy)],'fur_light')
    def leg(hip,foot,far=False,front=False):
        x,y=hip;u,v=foot;mid=((x+u)//2+(-2 if front else 2),(y+v)//2)
        l([(x,y),mid,(u,v-2)],'shadow' if far else 'fur_dark',4 if far else 5)
        if not far:
            l([(x-1,y),mid,(u,v-3)],'fur',3);l([mid,(u,v-4)],'fur_light')
        p([(u-3,v-3),(u+1,v-3),(u+3,v-1),(u+3,v),(u-3,v)],'bone_deep' if far else 'fur_dark');l([(u-1,v-2),(u+2,v-1)],'bone_mid' if not far else 'cloth_dark')
    # Two far legs, deep chest and rising haunch; foot contact is not a whole-sprite bob.
    leg((24+dx,26+dy),(22-bf//2,37),True);leg((39+dx,26+dy),(39-ff//2,37),True,True)
    p([(17+dx,20+dy),(23+dx,15+dy),(30+dx,17+dy),(36+dx,15+dy),(43+dx,19+dy),(43+dx,28+dy),(36+dx,32+dy),(26+dx,29+dy),(19+dx,30+dy),(15+dx,25+dy)],'fur_dark')
    p([(17+dx,21+dy),(23+dx,17+dy),(29+dx,19+dy),(35+dx,17+dy),(40+dx,20+dy),(38+dx,26+dy),(31+dx,28+dy),(24+dx,25+dy),(18+dx,27+dy)],'fur')
    p([(20+dx,20+dy),(24+dx,17+dy),(29+dx,19+dy),(28+dx,21+dy),(22+dx,23+dy)],'fur_light')
    # Bony shoulder crest and two stepped dorsal ridges signal a dangerous beast.
    p([(30+dx,18+dy),(32+dx,10+dy),(35+dx,14+dy),(37+dx,12+dy),(39+dx,17+dy),(42+dx,19+dy),(39+dx,24+dy),(34+dx,23+dy)],'bone_deep')
    p([(31+dx,18+dy),(32+dx,11+dy),(35+dx,15+dy),(37+dx,13+dy),(38+dx,18+dy),(36+dx,20+dy)],'bone_mid');d(32+dx,12+dy,'bone_hi')
    l([(24+dx,18+dy),(25+dx,15+dy),(27+dx,19+dy)],'bone_deep',2)
    leg((23+dx,26+dy),(20+bf,38));leg((37+dx,26+dy),(37+ff,38),front=True)
    # Neck and head with an articulated jaw. The triangular ears and snout
    # are authored in head-space, not a copy of a humanoid sprite.
    X=40+hx;Y=20+hy
    p([(34+dx,20+dy),(X-5,Y-3),(X+1,Y+2),(X-1,Y+10),(37+dx,29+dy)],'fur_dark')
    def head(points,key):p([(X+x,Y+y) for x,y in points],key)
    def hl(points,key,w=1):l([(X+x,Y+y) for x,y in points],key,w)
    head([(-5,1),(-8,-6),(-4,-4),(-2,-8),(1,-5),(4,-3),(7,0),(10,1),(10,5),(5,7),(-2,6)],'fur_dark')
    head([(-5,0),(-4,-4),(-2,-7),(0,-4),(4,-2),(6,0),(9,1),(8,4),(4,5),(-3,4)],'bone_deep')
    head([(-4,0),(-2,-5),(1,-3),(5,0),(8,1),(8,3),(3,3),(-2,2)],'bone_mid');hl([(-3,-2),(0,-3),(3,-1)],'bone_hi')
    head([(4,1),(10,2),(10,4),(6,5),(4,3)],'bone_mid');hl([(5,1),(8,2)],'bone_hi');head([(9,1),(11,2),(10,4),(8,3)],'ink')
    head([(0,-1),(3,0),(4,2),(1,2)],'ink');d(X+2,Y,'eye');d(X+2,Y-1,'bone_hi')
    # Open dark mouth between skull and hinged lower jaw; at hit close jaws again.
    if g:
        head([(0,4),(8,4),(9,5+g),(5,7+g),(0,7)],'ink')
        head([(2,6),(6,5+g),(9,5+g),(7,7+g),(4,8+g),(0,7)],'jaw')
        head([(0,7),(5,8+g),(9,5+g),(10,6+g),(7,10+g),(3,10+g),(-1,8)],'bone_deep')
        hl([(3,9+g),(7,9+g),(9,7+g)],'bone_mid')
        head([(6,4),(8,4),(7,7)],'bone_hi');head([(5,8+g),(7,8+g),(6,6+g)],'bone_hi')
    else:
        head([(0,5),(6,5),(10,4),(10,6),(7,8),(1,8),(-1,7)],'bone_deep');hl([(3,6),(8,6)],'ink');d(X+7,Y+6,'bone_hi')
    out=a.outline(mode='cross').image
    socket=[X+10,Y+4+g//2]
    if direction=='west':
        m=Image.new('RGBA',SIZE);m.alpha_composite(out.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(1,0));out=m;socket=[64-socket[0],socket[1]]
    return out,{'jaw_tip':socket}

def export(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);name='ironjaw-hound';source='scripts/beast_combat.py'
    render('idle',0)[0].save(out/f'{name}.png')
    rec={'id':name,'kind':'monster','file':f'{name}.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':source,'clips':[],'required_clips':[],'palette':sorted(set(P.values()))}
    for direction in ('east','west'):
        for action,(ds,loop) in DURATIONS.items():
            rendered=[render(action,j,direction) for j in range(len(ds))];ims=[r[0] for r in rendered];p=out/f'{name}-{action}-{direction}.png';meta=write_sheet(ims,p,ds,anchor=ANCHOR,clip_id=action,direction=direction,loop=loop,sockets=[r[1] for r in rendered])
            if action=='attack':meta.update(phases=list(PHASES),events=[{'frame':4,'type':'bite_contact'}],hitstop_hint_ms=35)
            p.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n');write_gif(ims,p.with_suffix('.gif'),ds,scale=4,background='#4b5658');rec['clips'].append(p.with_suffix('.json').name);rec['required_clips'].append({'id':action,'direction':direction})
    m={'schema_version':1,'alpha_policy':'binary','palette':sorted(set(P.values())),'assets':[rec]};(out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');return m
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();export(a.out)
