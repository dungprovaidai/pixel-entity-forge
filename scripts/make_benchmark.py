#!/usr/bin/env python3
"""Build the editable example family; not a substitute for designing custom assets."""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse, json, math
from pixelkit import PixelCanvas, write_sheet, write_gif, pixel_preview
from dragon_example import dragon, P as DRAGON_RGBA

ROOT=Path(__file__).resolve().parents[1]
PAL=json.loads((ROOT/'assets/palette.json').read_text())

def canvas(n=32): return PixelCanvas((n,n),PAL)

def hero(role='scavenger', action='idle', frame=0, direction='south'):
    """Compact pose-based humanoid. Shared anchors; distinct hair/helmet and costume shapes.
    This benchmark implements south-facing idle/walk only. The north/east/west
    architecture example is provided separately in assets/anchors.
    """
    if direction!='south' or role not in ('scavenger','knight','mage') or action not in ('idle','walk'):
        raise ValueError('Unsupported benchmark role/action/direction')
    a=canvas(); r,p,l,d=a.rect,a.poly,a.line,a.dot
    f=frame% (8 if action=='walk' else 4)
    stride=[0,1,2,1,0,-1,-2,-1][f] if action=='walk' else 0
    bob=[0,0,-1,-1,0,0,-1,-1][f] if action=='walk' else [0,0,-1,0][f]
    dark,mid,light={'scavenger':('green_dark','green','green_light'),'knight':('steel_dark','steel','steel_light'),'mage':('violet_dark','violet','violet_light')}[role]
    # Body and planted contact. Draw feet separately so limbs really move.
    if role!='knight':p([(11,13+bob),(20,13+bob),(23,23),(20,24),(16,23),(10,24),(8,22)],dark)
    left=26-max(0,stride); right=26-max(0,-stride)
    r((11,21,15,left),'cloth_dark');r((17,21,21,right),'cloth_dark')
    r((10,left,15,left+2),'shadow');r((17,right,22,right+2),'shadow')
    l([(11,left),(14,left)],'wood');l([(18,right),(21,right)],'wood')
    # Far sleeve and torso; preserve clear gaps and deliberate internal separations.
    far=17+(1 if stride>0 else -1 if stride<0 else 0)
    p([(9,14+bob),(13,14+bob),(12,far+1),(10,far+3),(8,far+2)],dark)
    r((8,far+2,10,far+4),'shadow')
    p([(11,13+bob),(20,13+bob),(22,16+bob),(20,22),(12,22),(10,17+bob)],mid)
    p([(11,14+bob),(15,14+bob),(16,17+bob),(12,18+bob)],light)
    if role=='knight':
        p([(11,14+bob),(19,14+bob),(21,16+bob),(19,19),(13,19),(11,17+bob)],'steel_light')
        p([(12,16+bob),(19,16+bob),(18,18),(14,18)],'steel')
        r((8,14+bob,11,16+bob),'steel_light');r((20,14+bob,23,16+bob),'steel')
        l([(12,19),(19,19)],'steel_dark')
    elif role=='mage':
        p([(12,18),(19,18),(22,25),(18,25),(16,24),(11,25),(10,24)],mid)
        l([(13,18),(12,23)],light);l([(18,19),(20,23)],dark)
    else:
        p([(9,14+bob),(12,12+bob),(16,14+bob),(14,17+bob),(10,17+bob)],light)
        l([(19,15+bob),(16,18),(13,20)],'wood_dark');l([(20,15+bob),(17,18)],'wood_light')
    r((12,20,20,21),'wood_dark');r((15,20,17,21),'gold')
    # Head layer, with a deliberately readable 3/4 face.
    def hp(pts,c): p([(x,y+bob) for x,y in pts],c)
    def hr(box,c): x,y,xx,yy=box;r((x,y+bob,xx,yy+bob),c)
    hp([(10,5),(13,3),(18,3),(21,5),(22,9),(21,12),(19,14),(13,14),(10,11),(9,8)],'hair')
    hp([(12,7),(19,7),(21,9),(21,11),(19,13),(13,13),(11,11),(11,9)],'skin')
    hr((12,9,12,11),'skin_dark');hr((14,12,18,12),'skin_light')
    if role=='scavenger':
        hp([(10,5),(13,3),(19,4),(21,6),(21,8),(18,7),(16,10),(15,7),(12,9),(10,9)],'hair_dark')
        hp([(11,5),(13,4),(17,4),(15,5),(12,7),(11,7)],'hair_light')
    elif role=='knight':
        hp([(9,6),(12,3),(18,3),(22,6),(23,10),(21,12),(19,8),(12,8),(11,12),(9,10)],'steel_dark')
        hp([(11,5),(13,4),(18,4),(21,6),(21,7),(11,7)],'steel')
        hr((13,4,17,5),'steel_light');hr((10,7,21,7),'steel_light');hr((15,6,16,8),'steel_light')
    else:
        hp([(8,8),(10,4),(14,3),(19,3),(23,7),(23,12),(20,15),(20,9),(17,6),(13,8),(11,13),(9,12)],dark)
        hp([(10,6),(14,3),(18,4),(21,7),(18,6),(16,5),(13,6),(11,9)],mid)
        hr((13,4,15,4),light)
    hr((14,9,14,10),'ink');hr((19,9,19,10),'ink')
    if role=='scavenger':
        hp([(11,13),(15,14),(19,14),(21,12),(21,15),(18,17),(13,16),(11,15)],'red_dark')
        hp([(11,13),(15,14),(19,14),(20,13),(20,15),(17,16),(13,15)],'red')
    elif role=='mage':
        hp([(11,13),(16,14),(21,13),(20,16),(13,16)],'violet_dark')
        hr((16,14,17,15),'gold')
    # Near sleeve, glove and gear use the same hand socket.
    hy=20-(1 if stride>0 else -1 if stride<0 else 0)
    p([(20,15+bob),(23,15+bob),(24,hy),(22,hy+1),(20,hy-1)],dark)
    l([(21,16+bob),(22,hy-1)],mid,2);r((22,hy,24,hy+1),'shadow')
    if role=='scavenger':
        p([(7,20),(11,20),(12,24),(10,25),(7,24)],'ink');r((8,21,10,24),'wood');r((8,21,10,22),'wood_light');d(9,23,'gold')
        r((23,hy+2,25,hy+3),'ink');r((22,hy+4,26,hy+6),'wood_dark');r((23,hy+4,25,hy+5),'gold');d(24,hy+4,'gold_light')
    elif role=='knight':
        # A small sword plus broad shield; sword follows the glove.
        p([(24,hy-1),(27,hy+2),(29,hy+6),(27,hy+5),(23,hy+1)],'steel_light','steel_dark')
        l([(22,hy+1),(25,hy-1)],'gold');p([(7,16),(12,15),(14,17),(13,23),(10,25),(7,22)],'steel_dark')
        p([(8,17),(12,16),(13,18),(12,22),(10,23),(8,21)],'steel');l([(9,17),(9,21)],'steel_light');d(11,19,'gold')
    else:
        l([(24,10),(24,27)],'wood_dark',3);l([(23,12),(23,26)],'wood_light')
        p([(24,5),(27,8),(26,11),(24,12),(21,9),(22,7)],'teal_dark')
        p([(24,6),(26,8),(25,10),(23,10),(22,8)],'teal');l([(24,6),(23,8),(24,9)],'teal_light');d(24,7,'white')
    return a.outline()

def slime(frame=0):
    a=canvas();r,p,l,d=a.rect,a.poly,a.line,a.dot
    # A springy body with a grounded foot and two asymmetric interior features.
    h=[0,1,2,2,1,0][frame%6]; spread=[0,0,-1,-1,0,1][frame%6]
    p([(6-spread,24),(6,19-h),(9,14-h),(13,11-h),(18,10-h),(23,13-h),(26,19-h),(26+spread,24),(23,27),(9,27)],'teal_dark')
    p([(7,23),(8,18-h),(12,14-h),(18,12-h),(22,14-h),(24,19-h),(24,24),(20,25),(10,25)],'teal')
    p([(9,18-h),(13,14-h),(18,13-h),(20,14-h),(18,16-h),(12,17-h),(10,21-h)],'teal_light')
    r((12,20-h,13,22-h),'ink');r((20,19-h,21,21-h),'ink');d(12,20-h,'white');d(20,19-h,'white')
    l([(15,23-h),(17,24-h),(19,23-h)],'teal_dark');d(9,22,'teal_light')
    return a.outline()

def bat(frame=0):
    a=canvas();p,l,r,d=a.poly,a.line,a.rect,a.dot
    w=[0,2,4,2,0,-2][frame%6]
    # Hinged wings vary in silhouette; torso stays around the same flight anchor.
    for side in (-1,1):
        def T(x,y): return (16+side*x,y)
        p([T(3,15),T(7,10-w),T(13,6-w),T(13,15),T(10,14),T(8,19),T(6,16),T(3,20)],'violet_dark')
        p([T(5,15),T(8,11-w),T(12,8-w),T(11,13),T(9,13),T(7,16)],'violet')
        l([T(4,15),T(8,11-w),T(12,8-w)],'violet_light')
        l([T(8,11-w),T(8,16)],'violet_dark')
    p([(12,12),(11,7),(15,10),(18,10),(21,7),(20,13),(21,17),(19,22),(16,24),(13,22),(11,17)],'shadow')
    p([(13,12),(17,11),(19,14),(19,19),(16,21),(13,19)],'violet')
    p([(12,8),(14,11),(13,12)],'red_dark');p([(20,8),(18,11),(19,12)],'red_dark')
    r((13,15,14,16),'red_light');r((18,15,19,16),'red_light');d(16,18,'ink');d(15,20,'white');d(18,20,'white')
    return a.outline()

def rat(frame=0):
    a=canvas();p,l,r,d=a.poly,a.line,a.rect,a.dot
    t=[0,1,2,1,0,-1][frame%6]
    # Low, horizontal creature silhouette with a pointed nose and curled tail.
    l([(19,21),(24,21),(27,18+t),(28,13+t),(26,10+t)],'wood_dark',2)
    l([(21,21),(25,20),(27,17+t),(27,14+t)],'skin_dark')
    p([(7,18),(10,15),(16,14),(21,16),(24,20),(21,24),(11,24),(6,22)],'hair')
    p([(9,18),(12,16),(17,15),(21,17),(20,20),(14,20),(9,21)],'hair_light')
    p([(5,19),(7,15),(12,15),(14,20),(11,23),(5,23),(3,21)],'hair_dark')
    p([(7,18),(10,17),(12,20),(10,21),(5,21)],'hair')
    p([(8,15),(7,12),(9,10),(12,11),(13,15),(11,17)],'hair_dark')
    p([(9,12),(11,12),(12,14),(10,15),(9,14)],'skin_dark')
    p([(15,16),(14,12),(16,11),(18,13),(18,16)],'hair_dark')
    r((7,17,8,18),'ink');d(7,17,'red_light');d(4,21,'skin_light')
    l([(10,22),(8,24),(6,24)],'skin_dark',2);l([(19,23),(20,25),(17,25)],'skin_dark',2)
    d(5,19,'hair_light');l([(4,22),(3,22)],'ink')
    return a.outline()

def weapon(kind):
    a=canvas(24);p,l,r,d=a.poly,a.line,a.rect,a.dot
    # Native diagonal inventory icons, distinct silhouettes and intentional material ramps.
    if kind=='sword':
        p([(7,15),(17,5),(21,3),(20,8),(10,18)],'steel');p([(9,15),(18,6),(21,3),(19,7),(10,17)],'steel_light');l([(10,17),(19,8)],'steel_dark')
        p([(6,13),(12,19),(10,20),(4,14)],'gold_dark');l([(5,14),(10,19)],'gold')
        l([(8,17),(5,20)],'wood_dark',3);l([(7,18),(5,20)],'wood_light');d(5,20,'gold_light')
    elif kind=='axe':
        l([(7,20),(16,7)],'wood_dark',3);l([(7,19),(15,8)],'wood_light')
        p([(11,4),(15,3),(18,4),(21,8),(20,13),(17,15),(13,13),(14,10),(10,7)],'steel_dark')
        p([(12,5),(16,4),(19,6),(20,9),(19,12),(17,13),(15,12),(16,9),(12,7)],'steel');l([(19,6),(20,9),(19,12),(17,13)],'steel_light');r((13,7,15,8),'gold_dark')
    elif kind=='dagger':
        p([(9,12),(15,5),(19,4),(18,10),(13,16)],'steel');p([(10,12),(16,6),(19,4),(16,10),(12,14)],'steel_light');l([(12,15),(17,9)],'steel_dark')
        p([(7,11),(10,14),(15,16),(13,18),(10,16),(7,14),(6,13)],'gold');l([(10,16),(6,20)],'wood_dark',3);l([(9,17),(6,19)],'wood_light');r((4,19,6,21),'gold_dark')
    elif kind=='staff':
        l([(6,20),(16,7)],'wood_dark',3);l([(6,19),(15,7)],'wood_light');l([(7,18),(10,15)],'gold_dark',2)
        p([(13,8),(12,4),(15,2),(19,3),(21,6),(19,10),(15,11)],'gold_dark')
        p([(14,7),(14,4),(17,3),(20,6),(18,9),(16,10)],'violet');p([(14,4),(17,3),(17,6),(15,8)],'violet_light');d(17,4,'gem');d(19,6,'white');l([(13,9),(15,11),(18,10)],'gold')
    elif kind=='bow':
        p([(4,6),(9,3),(15,3),(20,6),(21,10),(21,15),(17,20),(14,21),(16,17),(17,14),(17,9),(14,6),(9,5),(6,8)],'wood_dark')
        l([(5,6),(9,4),(15,4),(19,7),(20,11),(20,15),(16,20)],'wood_light',2);l([(6,7),(15,20)],'white');l([(17,9),(19,12),(17,15)],'gold_dark',2)
    elif kind=='shield':
        p([(12,3),(21,7),(20,15),(16,19),(12,21),(8,19),(4,15),(3,7)],'steel_dark')
        p([(12,5),(19,8),(18,15),(15,18),(12,20),(8,17),(6,14),(5,8)],'wood_dark')
        p([(12,6),(17,8),(17,14),(14,17),(12,18),(8,15),(7,9)],'wood');l([(8,9),(8,15)],'wood_light');l([(12,6),(12,18)],'gold_dark',2)
        l([(4,8),(5,14),(8,18),(12,21)],'steel_light');r((10,11,14,14),'gold_dark');r((11,11,13,13),'gold');d(11,11,'gold_light')
    else:raise ValueError(kind)
    # Some designs approach the edge; outer outline is required to fit.
    return a.outline()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    records=[]; groups={}; palettes=set(PAL.values())|{'#'+bytes(v[:3]).hex() for v in DRAGON_RGBA.values()}
    def add(name,im,kind,anchor,clips=None):
        im=im.image if isinstance(im,PixelCanvas) else im
        im.save(out/f'{name}.png');groups[name]=im
        rec={'id':name,'kind':kind,'file':f'{name}.png','size':list(im.size),'anchor_px':list(anchor),'source':'scripts/dragon_example.py' if name=='dragon' else 'scripts/make_benchmark.py','clips':[]}
        if clips:
            for clip,frames,durs in clips:
                path=out/f'{name}-{clip}.png'; meta=write_sheet(frames,path,durs,anchor=anchor,clip_id=clip,direction='south' if kind=='character' else 'profile')
                write_gif(frames,out/f'{name}-{clip}.gif',durs,scale=3 if name=='dragon' else 4)
                rec['clips'].append(path.with_suffix('.json').name)
        records.append(rec)
    for name in ['scavenger','knight','mage']:
        idle=[hero(name,'idle',i) for i in range(4)];walk=[hero(name,'walk',i) for i in range(8)]
        add(name,idle[0],'character',(16,29),[('idle',idle,[240,240,180,240]),('walk',walk,[100]*8)])
    for name,fn in [('slime',slime),('bat',bat),('rat',rat)]:
        frames=[fn(i) for i in range(6)]
        add(name,frames[0],'monster',(16,28) if name=='slime' else ((16,24) if name=='bat' else (16,26)),[('idle',frames,[150,120,100,120,150,180])])
    ds=[dragon(i) for i in range(8)];add('dragon',ds[0],'boss',(32,50),[('idle',ds,[240,160,160,200,160,100,160,220])])
    for name in ['sword','axe','dagger','staff','bow','shield']:
        add(name,weapon(name),'equipment',(12,22))
    manifest={'schema_version':1,'style':'outlined-adventure-v1','alpha_policy':'binary','palette':sorted(palettes),'assets':records}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    # Integer scale contact sheet. Keep each native source unchanged.
    board=Image.new('RGB',(792,710),'#242530');d=ImageDraw.Draw(board)
    d.text((24,22),'PIXEL ENTITY FORGE  /  BENCHMARK 01',fill='#f1ecdc')
    d.text((24,42),'NATIVE 24 / 32 / 64 PX    |    ORIGINAL CODE-AUTHORED SPRITES',fill='#a5a2ad')
    def show(name,x,y,w,h,s):
        d.rounded_rectangle((x,y,x+w,y+h),radius=6,fill='#bdb9ab')
        im=groups[name].resize((groups[name].width*s,groups[name].height*s),Image.Resampling.NEAREST)
        board.paste(im,(x+(w-im.width)//2,y+(h-22-im.height)//2),im)
        d.text((x+w//2,y+h-11),f'{name.upper()}  {groups[name].width}px',fill='#302c3c',anchor='mm')
    for i,name in enumerate(['scavenger','knight','mage','rat','slime','bat']):
        show(name,24+(i%3)*252,72+(i//3)*162,240,150,4)
    show('dragon',24,396,240,288,3)
    for i,name in enumerate(['sword','axe','dagger','staff','bow','shield']):
        show(name,276+(i%3)*168,396+(i//3)*144,156,132,4)
    board.save(out/'contact-sheet.png')
    print(f'Built {len(records)} assets and {sum(len(r["clips"]) for r in records)} animation sheets in {out}')
if __name__=='__main__':main()
