#!/usr/bin/env python3
"""Native-grid reference rig with anatomical arm lengths and real handle contacts.
One-handed sword and two-handed greatsword/spear. Original CPU-only source.
64px action cell, unchanged 32px body scale. All coordinates relative to foot anchor.
"""
import argparse, json, math, re
from pathlib import Path
from PIL import Image, ImageDraw
from pixelkit import PixelCanvas, write_sheet, write_gif, pixel_preview
from pose_engine import render as render_body, config_from, RAMPS
from combat_rig import PALETTE, composite, body_layer, mirror, outline
SIZE=(64,64); ANCHOR=(32,44); DIRECTIONS=('south','east','north','west')
WEAPONS={'sword':dict(reach=17,pommel=4,guard=4,hands=1),
         'greatsword':dict(reach=19,pommel=9,guard=4,hands=2),
         'spear':dict(reach=19,pommel=10,guard=9,hands=2)}
TIMES={'idle':[220,180,220,200], 'walk':[100]*8, 'attack':[100,90,140,50,70,90,100,110]}
PHASES=['ready','anticipate','windup','strike','follow','settle','recover','ready']
# (torso_dx, torso_dy, dominant grip_x, grip_y, screen_angle, back foot_x, front foot_x)
# Positions are explicitly authored in body scale. No tip-centered rotation.
POSES={
'east':[(0,0,8,-11,-50,-3,3),(-1,0,7,-14,-72,-4,3),(-1,-1,7,-18,-105,-5,3),(3,0,11,-13,-15,-4,7),(3,1,10,-8,45,-4,7),(2,1,8,-8,75,-3,6),(1,0,8,-10,0,-3,4),(0,0,8,-11,-50,-3,3)],
'south':[(0,0,-5,-11,145,-4,4),(-1,0,-7,-14,-175,-5,4),(-1,-1,-7,-17,-140,-5,4),(0,1,-3,-7,100,-5,5),(1,1,2,-8,35,-4,5),(1,1,1,-9,40,-4,5),(0,0,-3,-10,115,-4,4),(0,0,-5,-11,145,-4,4)],
'north':[(0,0,5,-15,-55,-4,4),(1,0,7,-13,0,-4,5),(1,0,8,-12,45,-4,5),(0,-2,7,-19,-80,-5,5),(-1,-1,5,-16,-115,-5,4),(-1,0,3,-15,-135,-5,4),(0,0,4,-15,-80,-4,4),(0,0,5,-15,-55,-4,4)],
}
# Two-handed spear uses a straight thrust. Hands are arranged along the shaft.
THRUST={
'east':[(0,0,8,-11,-8,-3,3),(-1,0,5,-11,-8,-4,3),(-2,0,3,-11,-8,-5,3),(3,0,10,-11,-8,-4,7),(3,0,10,-11,-8,-4,7),(2,0,9,-11,-8,-3,6),(0,0,8,-11,-8,-3,4),(0,0,8,-11,-8,-3,3)],
'south':[(0,0,-1,-12,75,-4,4),(0,0,-1,-14,75,-4,4),(0,-1,-1,-16,75,-4,4),(0,1,-1,-7,75,-5,5),(0,1,-1,-7,75,-5,5),(0,1,-1,-9,75,-4,5),(0,0,-1,-11,75,-4,4),(0,0,-1,-12,75,-4,4)],
'north':[(0,0,4,-15,-95,-4,4),(0,0,4,-13,-95,-4,4),(0,1,2,-11,-95,-4,4),(0,-2,4,-21,-95,-5,5),(0,-2,4,-21,-95,-5,5),(0,-1,4,-18,-95,-4,5),(0,0,4,-16,-95,-4,4),(0,0,4,-15,-95,-4,4)],
}

def pt(x,y):return (ANCHOR[0]+x,ANCHOR[1]+y)
def offset(p,dist,angle,k=0):
    u,v=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return round(p[0]+dist*u-k*v),round(p[1]+dist*v+k*u)
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def blank():return Image.new('RGBA',SIZE)

def solve_elbow(s,h,prefer=(0,1)):
    """Search the integer lattice for an elbow near two fixed 5px bones.
    Reject unreachable targets rather than stretch the arm to the weapon.
    """
    if dist(s,h)>11:raise ValueError(f'Hand outside 10px arm reach: {s} -> {h}')
    choices=[]
    for x in range(s[0]-6,s[0]+7):
        for y in range(s[1]-6,s[1]+7):
            e=(x,y);a,b=dist(s,e),dist(e,h)
            if not 3.8<=a<=6.2 or not 3.8<=b<=6.2:continue
            bias=(x-(s[0]+h[0])/2)*prefer[0]+(y-(s[1]+h[1])/2)*prefer[1]
            choices.append(((a-5)**2+(b-5)**2-.22*bias,e))
    if not choices:raise ValueError(f'No anatomical elbow for {s} -> {h}')
    return min(choices)[1]

def weapon_geometry(kind,g,ang,pal,size=SIZE):
    """Guard is forward of knuckles; second grip lies behind primary. One mesh
    for held sprite and icon. Hilt and blade never start inside the fist.
    """
    spec=WEAPONS[kind];L,H,G=spec['reach'],spec['pommel'],spec['guard'];a=PixelCanvas(size,pal)
    def p(t,k=0):return offset(g,t,ang,k)
    def P(points,c):a.poly([p(t,k) for t,k in points],c)
    def line(points,c,w=1):a.line([p(t,k) for t,k in points],c,w)
    if kind=='spear':
        line([(-H,0),(G+1,0)],'wood_dark',3);line([(-H+1,0),(G,0)],'wood_light')
        P([(G,-1),(L-5,-3),(L,0),(L-5,3),(G,1)],'steel_dark')
        P([(G+1,0),(L-5,-3),(L,0)],'steel_light');line([(G+1,0),(L-1,0)],'white')
        line([(G-1,-1),(G-1,1)],'gold_dark');a.dot(*p(G-1,-1),'gold_light')
    else:
        width=2 if kind=='sword' else 3
        line([(-H+1,0),(G,0)],'wood_dark',3);line([(-H+1,-1),(G-1,-1)],'wood_light')
        # Pommel and wrapped handle are visible away from the gauntlet.
        P([(-H,-1),(-H+1,-2),(-H+2,-1),(-H+2,1),(-H+1,2),(-H,1)],'gold_dark');a.dot(*p(-H+1,-1),'gold_light')
        P([(G+1,-width),(L-4,-width),(L,0),(L-3,width),(G+1,width)],'steel_dark')
        P([(G+1,-width),(L-4,-width),(L,0),(G+1,0)],'steel_light')
        P([(G+1,0),(L-1,0),(L-3,width-1),(G+1,width-1)],'steel')
        line([(G+2,0),(L-2,0)],'white')
        if kind=='greatsword':line([(G+3,1),(L-5,1)],'teal_dark')
        # Narrow quillons: never use the guard as the rotation socket.
        P([(G-1,-width),(G,-width-1),(G+1,-width),(G+1,width),(G,width+1),(G-1,width)],'gold_dark')
        line([(G,-width),(G,width)],'gold');a.dot(*p(G,-width),'gold_light')
    return outline(a.image,pal),{'weapon_tip':p(L),'weapon_pommel':p(-H),'guard':p(G),'handle_primary':g,'handle_secondary':p(-5)}

def arm_parts(s,e,h,pal,armor=True,far=False,cloth="moss"):
    """Upper and forearm drawn separately, with an elbow crease and cuff.
    One dark edge is kept between overlapping limb and chest, not gold dots.
    """
    dark,mid,light=('steel_dark','steel','steel_light') if armor else RAMPS[cloth]
    if far:light=mid;mid=dark
    up=PixelCanvas(SIZE,pal);fore=PixelCanvas(SIZE,pal)
    # Thick upper arm, tapered forearm; integer raster clusters and rounded endcaps.
    up.line([s,e],'ink',5);up.line([s,e],dark,3)
    up.line([s,((s[0]+e[0])//2,(s[1]+e[1])//2)],mid,3)
    if armor:
        x,y=s;up.poly([(x-3,y),(x-2,y-2),(x+1,y-2),(x+3,y),(x+2,y+2),(x-2,y+2)],'ink')
        up.poly([(x-2,y),(x-1,y-1),(x+1,y-1),(x+2,y),(x+1,y+1),(x-2,y+1)],mid)
        up.line([(x-1,y-1),(x+1,y-1)],light)
    else:up.dot(s[0]-1,s[1]-1,light)
    fore.line([e,h],'ink',5);fore.line([e,h],dark,3)
    fore.line([e,((e[0]+h[0])//2,(e[1]+h[1])//2)],mid,2)
    fore.dot(e[0]-1,e[1]-1,light)
    return up.image,fore.image

def hand(g,ang,pal,armor=True):
    a=PixelCanvas(SIZE,pal);p=lambda t,k:offset(g,t,ang,k)
    # Four fingers cross the handle, thumb folds back along it. Preserve actual
    # knuckle center; no yellow pixel pretending that a guard is a hand.
    a.poly([p(-2,-1),p(-1,-2),p(1,-1),p(2,0),p(1,1),p(-1,1),p(-2,0)],'ink')
    a.poly([p(-1,-1),p(1,-1),p(1,0),p(0,1),p(-1,0)],'steel_dark' if armor else 'wood_dark')
    a.line([p(-1,-1),p(1,-1)],'steel' if armor else 'wood_light');a.dot(*p(-1,-1),'steel_light' if armor else 'wood_light')
    a.dot(*p(0,0),'steel_dark' if armor else 'wood_dark')
    return a.image

def render(kind,d,action='idle',i=0,preset='crownless-knight',overrides=None):
    if kind not in WEAPONS or d not in DIRECTIONS or action not in TIMES or not 0<=i<len(TIMES[action]):raise ValueError('Unsupported clip')
    f='east' if d=='west' else d;spec=WEAPONS[kind]
    cfg=config_from(preset,{**(overrides or {}),'weapon':'none'});pal={**PALETTE,**cfg.get('palette_override',{})}
    armor=cfg['outfit']=='armor';two=spec['hands']==2
    table=THRUST[f] if kind=='spear' else POSES[f]
    sx,sy,hx,hy,ang,lf,rf=table[i if action=='attack' else 0]
    if action=='walk':
        sy=[0,-1,-1,0,0,-1,-1,0][i];hy+=sy
    elif action=='idle':
        # breathing is shared by torso, both arms and hilt, not a moving loose weapon
        sy=[0,0,-1,0][i];hy+=sy
    # Distinct free hand for one-hand weapon. Two-hand contacts are derived from
    # physical handle locations, not from the other arm or the outline.
    main=pt(hx,hy);off=offset(main,-5,ang) if two else pt(sx+(-5 if f!='south' else 5),sy-8)
    if f=='east':sh1=pt(sx+2,sy-14);sh2=pt(sx+(-1 if two else -3),sy-14)
    elif f=='south':sh1=pt(sx-5,sy-14);sh2=pt(sx+5,sy-14)
    else:sh1=pt(sx+5,sy-14);sh2=pt(sx+(-2 if two else -5),sy-14)
    e1=solve_elbow(sh1,main,(-.3 if f=='south' else .3,1))
    e2=solve_elbow(sh2,off,(.6 if f=='south' else -.6,1))
    # Preserve authored head, torso and coat. Do not inherit the old rig arms.
    _,old,_=render_body(cfg,'walk' if action=='walk' else 'idle',f,i if action=='walk' else 0)
    old=dict(old)
    # render_body has its own walk vertical motion; only apply delta once.
    delta=(sx,0 if action=='walk' else sy)
    legs=body_layer(old['legs'])
    if action!='walk':
        a=PixelCanvas(SIZE,pal)
        for hipx,footx in ((sx-3,lf),(sx+3,rf)):
            hip=pt(hipx,sy-8);foot=pt(footx,-1);knee=((hip[0]+foot[0])//2+(1 if f=='east' and action=='attack' and i in (3,4) else 0),foot[1]-4)
            a.line([hip,knee,(foot[0],foot[1]-1)],'ink',4);a.line([hip,knee,(foot[0],foot[1]-1)],'steel_dark' if armor else 'cloth_dark',2)
            x,y=foot;toe=2 if f=='east' else 1
            a.poly([(x-2,y-2),(x+1,y-2),(x+toe,y),(x-2,y)],'wood_dark');a.line([(x-1,y-1),(x+1,y-1)],'wood_light')
        legs=a.image
    weapon,ws=weapon_geometry(kind,main,ang,pal)
    mu,mf=arm_parts(sh1,e1,main,pal,armor,cloth=cfg["cloth"]);ou,of=arm_parts(sh2,e2,off,pal,armor,True,cloth=cfg["cloth"])
    mh=hand(main,ang,pal,armor);oh=hand(off,ang if two else 90,pal,armor)
    # Upper far arm behind body; two-handed forearms reappear over torso at
    # physical contact. North view weapon and hands occlude behind the torso
    # when projected above the shoulders; blade still remains visible outside it.
    # All named layers use the same ordering contract across every pose.
    behind=(f=='north')
    torso=body_layer(old['torso'],delta)
    if armor and f=='east':
        # Dedicated profile breastplate: don't reuse a front-facing shoulder plate.
        a=PixelCanvas(SIZE,pal);P=lambda pts,col:a.poly([pt(sx+x,sy+y) for x,y in pts],col)
        P([(-5,-17),(3,-17),(6,-14),(5,-9),(3,-8),(-4,-8),(-6,-12)],'steel_dark')
        P([(-4,-16),(3,-16),(5,-14),(4,-11),(1,-10),(-4,-12)],'steel')
        P([(-3,-16),(2,-16),(4,-14),(2,-13),(-1,-14)],'steel_light')
        a.line([pt(sx-4,sy-9),pt(sx+4,sy-9)],'wood_dark',2);a.dot(*pt(sx+3,sy-9),'gold')
        torso=a.image
    head_delta=(delta[0]+(1 if f=='east' and action=='attack' and i in (3,4) else 0),delta[1])
    body=[('cape',body_layer(old['cape'],delta)),('legs',legs),('off-upper',ou)]
    front=[('torso',torso),('head',body_layer(old['head'],head_delta)),('neck',body_layer(old['neck'],delta)),('accessory',body_layer(old['accessory'],delta))]
    # Unused far hand stays on its anatomically far side; avoid floating glove
    # on top of the belly. Two-hand forward grip must be physically attached.
    far_parts=[('off-forearm',of),('off-hand',oh)]
    main_parts=[('main-upper',mu),('main-forearm',mf),('weapon',weapon),('main-hand',mh)]
    if behind:
        order=body+far_parts+main_parts+front
    elif not two and f=='east':
        order=body+far_parts+front+main_parts
    else:
        order=body+front+[('main-upper',mu),('off-forearm',of),('main-forearm',mf),('weapon',weapon),('off-hand',oh),('main-hand',mh)]
    # Flatten one outer contour from the body and the actual limbs. Weapon has
    # its own outline. Composited layers are kept as a proof of exact export.
    bodyim=composite([im for name,im in order if name!='weapon']);ink=outline(bodyim,pal);onlyink=Image.new('RGBA',SIZE,pal['ink']);onlyink.putalpha(ink.getchannel('A'))
    ordered=[('body-ink',onlyink)]+order
    sockets={'shoulder_main':sh1,'elbow_main':e1,'hand_main':main,'shoulder_off':sh2,'elbow_off':e2,'hand_off':off,**ws}
    if d=='west':
        ordered=[(k,mirror(im)) for k,im in ordered];weapon=mirror(weapon);sockets={k:(64-p[0],p[1]) for k,p in sockets.items()}
    final=composite([im for _,im in ordered]);return final,ordered,{k:list(p) for k,p in sockets.items()}

def export(kind,out,preset='crownless-knight',overrides=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);cfg=config_from(preset,{**(overrides or {}),'weapon':'none'});pal={**PALETTE,**cfg.get('palette_override',{})}
    (out/'config.json').write_text(json.dumps({'weapon':kind,'preset':preset,'overrides':overrides or {}},indent=2)+'\n')
    weapon_geometry(kind,(16,29),-45,pal,(48,48))[0].save(out/'weapon-icon.png')
    render(kind,'south',preset=preset,overrides=overrides)[0].save(out/'entity.png')
    for d in DIRECTIONS:
        for action,ds in TIMES.items():
            frames=[render(kind,d,action,i,preset,overrides) for i in range(len(ds))];ims=[r[0] for r in frames]
            path=out/f'{action}-{d}.png';meta=write_sheet(ims,path,ds,anchor=ANCHOR,clip_id=action,direction=d,loop=action!='attack',sockets=[r[2] for r in frames]);meta['weapon']=kind;meta['grip_count']=WEAPONS[kind]['hands'];meta['layer_order_by_frame']=[[n for n,_ in r[1]] for r in frames];meta['layer_files']={n:path.stem+f'.layer-{n}.png' for n,_ in frames[0][1]}
            for name,_ in frames[0][1]:
                sheet=Image.new('RGBA',(64*len(ds),64))
                for i,(_,layers,_) in enumerate(frames):sheet.paste(dict(layers)[name],(64*i,0))
                lp=path.with_name(path.stem+f'.layer-{name}.png');sheet.save(lp)
            if action=='attack':
                meta.update(phases=PHASES,events=[{'frame':3,'type':'impact_window_start'},{'frame':4,'type':'impact_window_end'}]);write_gif(ims,path.with_suffix('.gif'),ds,scale=4,background='#555c5c')
            path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
    manifest={'schema_version':1,'alpha_policy':'binary','palette':sorted(set(pal.values())), 'assets':[{'id':kind+'-holder','kind':'character','file':'entity.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':'config.json','clips':[f'{a}-{d}.json' for d in DIRECTIONS for a in TIMES],'required_clips':[{'id':a,'direction':d} for d in DIRECTIONS for a in TIMES]}]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--weapon',choices=WEAPONS,default='greatsword');p.add_argument('--preset',default='crownless-knight');p.add_argument('--out',type=Path,required=True);a=p.parse_args();export(a.weapon,a.out,a.preset)
