#!/usr/bin/env python3
"""Original creature families and weapon evolution; native pixels, no image API."""
import argparse,json,math
from pathlib import Path
from PIL import Image
from pixelkit import PixelCanvas,write_sheet,write_gif,pixel_preview
from pose_engine import PALETTE

P={**PALETTE,'shell_dark':'#263d36','shell':'#52765b','shell_light':'#9bb96b','acid':'#e6d477','tongue':'#d26777','fang':'#eee3b7','curse':'#9bc9d8'}

def mimic(action,frame):
    a=PixelCanvas((32,32),P);p,r,l,d=a.poly,a.rect,a.line,a.dot
    # A chest mimic: anchored base, moving lid/jaw, legs take weight on attack.
    if action=='idle':gap=[2,3,3,2,2,1][frame];reach=0
    else:gap=[2,5,7,9,7,4,2,2][frame];reach=[0,0,1,2,2,1,0,0][frame]
    # Back legs then front legs; segmented feet are separate from chest base.
    for sx,side in [(8,-1),(23,1)]:
        p([(sx,22),(sx+side*(2+reach),25),(sx+side*(1+reach),27),(sx,27),(sx-side,24)],'red_dark')
        l([(sx,23),(sx+side,25)],'red');d(sx+side*(1+reach),27,'bone')
    p([(5,17),(25,17),(27,21),(25,25),(7,25),(4,22)],'wood_dark')
    p([(6,19),(25,19),(25,23),(7,24),(5,22)],'wood');l([(6,20),(24,20)],'wood_light')
    p([(5,16-gap),(9,13-gap),(22,13-gap),(26,16-gap),(25,20-gap),(6,20-gap)],'wood_dark')
    p([(7,16-gap),(10,14-gap),(21,14-gap),(24,16-gap),(23,18-gap),(7,18-gap)],'wood_light')
    # hinge/mouth cavity between hinged lid and base, jagged teeth, red tongue
    p([(6,19-gap),(25,19-gap),(25,20),(7,20)],'ink')
    if gap>=3:
        p([(12,19),(13,16),(17,16),(19,18),(21,20)],'red_dark')
        p([(13,19),(14,17),(17,17),(18,19)],'tongue')
        for x in (9,13,18,22):p([(x-1,19-gap),(x+1,19-gap),(x,21-gap)],'fang')
        for x in (11,20):p([(x-1,20),(x+1,20),(x,18)],'bone')
    # Brass rim, lock and rivets remain on respective moving lid/base.
    for x in (7,23):
        l([(x,15-gap),(x,19-gap)],'gold',2);l([(x,20),(x,24)],'gold_dark',2);d(x,21,'gold_light')
    r((13,14-gap,18,16-gap),'gold_dark');r((14,14-gap,17,15-gap),'gold');d(14,14-gap,'gold_light')
    if gap>=3:
        r((10,18-gap,11,19-gap),'acid');r((20,18-gap,21,19-gap),'acid');d(10,18-gap,'white');d(20,18-gap,'white')
    return a.outline(mode='cross')


def scarab(action,frame):
    a=PixelCanvas((32,32),P);p,l,r,d=a.poly,a.line,a.rect,a.dot
    f=frame%8;shift=[0,1,2,1,0,-1,-2,-1][f] if action=='walk' else 0
    # A wide carapace with real articulated legs and a separated horned head.
    for i,(sx,sy) in enumerate([(10,16),(13,21),(18,22),(21,19)]):
        v=shift if i%2 else -shift; tx=sx+(-4 if i<2 else 4)+v;ty=min(28,sy+5)
        l([(sx,sy),(tx,sy+2),(tx+(1 if i<2 else -1),ty)],'shell_dark',2);d(tx+(1 if i<2 else -1),ty,'bone_dark')
    p([(8,11),(12,7),(20,7),(25,11),(27,16),(24,21),(18,24),(11,22),(6,17)],'shell_dark')
    p([(9,11),(13,8),(18,8),(21,11),(21,17),(18,20),(12,20),(8,16)],'shell')
    p([(10,11),(13,9),(17,9),(19,11),(17,13),(12,14),(9,14)],'shell_light')
    p([(20,9),(24,12),(25,16),(22,20),(19,22),(18,20),(21,17),(22,12)],'green_dark')
    l([(19,9),(21,14),(19,20)],'ink');l([(13,15),(16,14),(18,15)],'green_dark')
    # Head shield and asymmetric antler/mandibles.
    p([(5,13),(9,13),(11,16),(9,20),(5,21),(3,18)],'shell_dark')
    p([(5,14),(8,14),(9,16),(7,18),(4,18)],'shell');d(5,15,'acid');d(6,15,'white')
    l([(5,18),(3,19),(3,18)],'bone',2);l([(7,20),(5,22),(3,21)],'bone_dark',2)
    # mossy mineral accents, clustered instead of noise
    p([(14,9),(16,8),(19,9),(18,11),(15,11)],'green_light');d(15,9,'acid');r((22,15,23,16),'gold_dark')
    return a.outline(mode='cross')


def bonehound(action,frame):
    a=PixelCanvas((48,32),P);p,l,r,d=a.poly,a.line,a.rect,a.dot
    if action=='run':s=[0,2,4,1,-2,-4, -1,1][frame];rise=[0,-1,-1,0,0,-1,-1,0][frame];jaw=1
    else:s=0;rise=[0,0,-1,-1,0,0][frame];jaw=2 if frame in (2,3) else 1
    # Curved tail and far legs in shadow, then deep rib cage and near legs.
    l([(33,17+rise),(39,15),(44,10),(43,7)],'bone_dark',2);d(43,7,'bone')
    for x,sgn in ((14,1),(31,-1)):
        foot=x+s*sgn;l([(x,20+rise),(foot-1,23),(foot+1,27)],'shadow',3);r((foot-1,27,foot+3,28),'bone_dark')
    p([(11,14+rise),(17,10+rise),(29,11+rise),(36,16+rise),(34,22+rise),(28,24+rise),(16,22+rise),(10,19+rise)],'shadow')
    p([(14,14+rise),(18,12+rise),(27,12+rise),(32,16+rise),(28,20+rise),(16,19+rise)],'cloth_dark')
    # Spine and curved bone ribs over dark body, not arbitrary random skeleton marks.
    l([(14,13+rise),(19,11+rise),(27,12+rise),(33,15+rise)],'bone',2)
    for x in (18,22,26):
        l([(x,13+rise),(x+2,16+rise),(x+1,20+rise)],'bone',2);d(x,13+rise,'bone_light')
    p([(28,12+rise),(34,14+rise),(35,18+rise),(31,21+rise),(27,18+rise)],'bone_dark')
    p([(29,13+rise),(32,14+rise),(33,16+rise),(30,18+rise),(28,16+rise)],'bone')
    for x,sgn in ((15,-1),(30,1)):
        foot=x+s*sgn;l([(x,19+rise),(foot+1,23),(foot,27)],'bone_dark',3);l([(x-1,20+rise),(foot,24),(foot-1,26)],'bone',2);r((foot-2,27,foot+2,28),'bone_dark');l([(foot-2,27),(foot,27)],'bone_light')
    # Skull with swept ears and a long snout. Jaw gap is visible in silhouette.
    p([(8,14+rise),(9,8+rise),(13,11+rise),(16,7+rise),(18,13+rise),(16,19+rise),(10,21+rise),(4,18+rise)],'bone_dark')
    p([(9,13+rise),(11,11+rise),(15,12+rise),(16,15+rise),(13,17+rise),(9,17+rise),(6,16+rise)],'bone')
    l([(9,13+rise),(11,12+rise),(14,13+rise)],'bone_light');p([(4,16+rise),(10,16+rise),(10,18+rise),(5,18+rise)],'bone_light')
    r((9,14+rise,11,15+rise),'ink');d(9,14+rise,'curse');d(10,14+rise,'white');d(4,16+rise,'ink')
    p([(5,19+rise+jaw),(11,19+rise),(13,20+rise),(9,21+rise+jaw),(6,21+rise+jaw)],'bone_dark');d(7,19+rise,'bone_light');d(11,18+rise,'bone_light')
    return a.outline(mode='cross')


def blade(tier):
    a=PixelCanvas((32,32),P);p,l,r,d=a.poly,a.line,a.rect,a.dot
    if tier=='broken-iron':
        p([(11,17),(18,10),(20,12),(18,14),(20,15),(15,21)],'steel_dark');p([(12,17),(18,11),(19,12),(16,14),(17,15),(13,19)],'steel');l([(12,17),(18,11)],'steel_light');d(15,17,'rust')
        l([(9,15),(15,21)],'wood_dark',3);l([(10,15),(15,20)],'wood_light');l([(11,19),(6,24)],'wood_dark',3);l([(10,20),(7,23)],'wood_light');r((5,24,7,26),'steel_dark')
    elif tier=='tempered-steel':
        p([(11,19),(24,5),(28,3),(26,9),(15,23)],'steel_dark');p([(12,19),(24,6),(28,3),(24,9),(14,21)],'steel_light');l([(15,21),(25,9)],'steel');l([(15,18),(22,11)],'steel_dark')
        p([(8,17),(13,18),(16,21),(17,25),(13,23),(10,21),(7,20)],'gold_dark');l([(8,18),(13,20),(16,23)],'gold_light');l([(12,22),(6,28)],'wood_dark',3);l([(11,23),(7,27)],'wood_light');r((5,27,7,28),'gold')
    elif tier=='crownfall-relic':
        p([(10,19),(17,13),(16,11),(21,6),(25,7),(29,3),(28,11),(25,13),(25,16),(16,23)],'steel_dark')
        p([(12,19),(21,9),(24,10),(28,4),(26,11),(23,13),(24,15),(15,21)],'steel');p([(12,19),(21,9),(24,10),(28,4),(25,11),(19,15),(14,21)],'steel_light')
        l([(15,19),(19,15),(22,14)],'teal_dark',2);l([(16,18),(19,15),(22,14)],'curse');d(22,14,'white')
        p([(6,17),(10,18),(13,20),(15,20),(19,18),(18,23),(14,25),(11,24),(9,21)],'gold_dark');l([(7,18),(11,20),(14,22),(17,21)],'gold');d(13,22,'curse');l([(12,24),(6,28)],'wood_dark',3);l([(11,24),(7,27)],'wood_light');r((5,27,7,28),'gold_dark');d(5,28,'curse')
    else:raise ValueError(tier)
    return a.outline(mode='cross')


def generate(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);records=[]
    definitions=[('ember-mimic',mimic,(32,32),(16,29),{'idle':([200]*6,True),'attack':([150,130,110,70,100,110,140,160],False)}),('mossback-scarab',scarab,(32,32),(16,29),{'walk':([100]*8,True)}),('bonehound',bonehound,(48,32),(24,30),{'idle':([190]*6,True),'run':([85]*8,True)})]
    for name,fn,size,anchor,actions in definitions:
        rec={'id':name,'kind':'monster','file':name+'.png','size':list(size),'anchor_px':list(anchor),'source':'scripts/creature_lab.py','clips':[]};first=None
        for action,(ds,loop) in actions.items():
            frames=[fn(action,i) for i in range(len(ds))];first=first or frames[0];path=out/f'{name}-{action}.png';write_sheet(frames,path,ds,anchor=anchor,clip_id=action,direction='profile',loop=loop)
            write_gif(frames,path.with_suffix('.gif'),ds,scale=4,background='#69786c');rec['clips'].append(path.with_suffix('.json').name)
        first.save(out/rec['file']);records.append(rec)
    for name in ('broken-iron','tempered-steel','crownfall-relic'):
        blade(name).save(out/f'{name}.png');records.append({'id':name,'kind':'equipment','file':name+'.png','size':[32,32],'anchor_px':[10,25],'source':'scripts/creature_lab.py','clips':[]})
    m={'schema_version':1,'alpha_policy':'binary','style':'outlined-adventure-v2','palette':sorted(set(P.values())),'assets':records};(out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');return m

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();generate(a.out)
