#!/usr/bin/env python3
"""V3 native-grid combat reference rig. Body scale stays 32px; action cell is 64px.
Uses the v2 original body/head art, articulated arms and explicit key poses.
Weapons are authored once in grip-space and used for both icons and held sprites.
"""
import argparse, json, math, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from pixelkit import PixelCanvas, write_sheet, write_gif, pixel_preview
from pose_engine import config_from, render as render_v2, PALETTE, RAMPS, DIRECTIONS
SIZE=(64,64); ANCHOR=(32,44); OFFSET=(16,15)
PALETTE={**PALETTE,'fx_core':'#f4fff0','fx_edge':'#b0ecf2','fx_mid':'#529ba9','fx_dark':'#38617a'}
# Distances are native pixels from the grip, not from the image center.
WEAPONS={
 'sword':{'reach':17,'handle':4,'kind':'sword'},
 'greatsword':{'reach':19,'handle':5,'kind':'greatsword'},
 'axe':{'reach':14,'handle':6,'kind':'axe'},
 'spear':{'reach':19,'handle':9,'kind':'spear'},
 'dagger':{'reach':9,'handle':3,'kind':'dagger'},
 'staff':{'reach':16,'handle':9,'kind':'staff'},
}
# Pose phases, duration, upper body shift x/y, main grip x/y relative to anchor,
# blade angle in screen degrees, far hand, two feet relative to anchor.
PHASES=('ready','anticipation','windup','strike','follow-through','settle','recover','ready')
DURATIONS=[100,100,145,45,65,100,115,125]
CLIPS={'idle':[240,180,220,200],'walk':[100]*8,'run':[75]*6,'attack':DURATIONS,'interact':[140,100,220,140],'hurt':[90,110,170]}
# Deliberate asymmetric attack arcs. Windup held, fast active stroke, slower return.
EAST=[(0,0,6,-9,-35,-5,-9,-3,0,3,0),(-2,1,-6,-12,-155,-7,-7,-5,0,3,0),(-2,-1,-3,-19,-115,-7,-9,-5,0,4,0),(3,0,9,-14,-18,-1,-8,-5,0,6,0),(4,2,10,-9,39,-2,-8,-4,0,7,0),(2,1,7,-7,72,-4,-7,-3,0,5,0),(1,0,6,-10,5,-5,-9,-3,0,4,0),(0,0,6,-9,-35,-5,-9,-3,0,3,0)]
SOUTH=[(0,0,6,-9,40,-6,-9,-3,0,3,0),(-1,-1,7,-16,-85,-6,-9,-4,0,4,0),(0,-2,5,-18,-35,-6,-8,-5,0,4,0),(1,1,8,-8,78,-6,-7,-5,0,5,1),(0,2,-3,-5,151,-7,-7,-5,0,6,1),(-1,1,-5,-7,180,-6,-8,-4,0,5,0),(0,0,5,-10,60,-6,-9,-3,0,4,0),(0,0,6,-9,40,-6,-9,-3,0,3,0)]
NORTH=[(0,0,6,-13,-55,-6,-10,-3,0,3,0),(1,1,8,-12,30,-6,-8,-4,0,4,0),(1,0,9,-17,-12,-6,-9,-4,0,5,0),(0,-2,5,-23,-95,-5,-12,-5,0,5,-1),(-2,-1,-5,-22,-157,-7,-10,-6,0,4,0),(-1,0,-7,-16,-180,-6,-8,-5,0,4,0),(0,0,5,-13,-70,-6,-10,-3,0,4,0),(0,0,6,-13,-55,-6,-10,-3,0,3,0)]
# Thrust travels along a straight line instead of spinning a spear like a sword.
THRUST={
 'east':[(6,-9,0),(3,-10,0),(-3,-10,0),(10,-12,0),(10,-12,0),(7,-11,0),(4,-10,0),(6,-9,0)],
 'south':[(9,-9,-85),(7,-13,30),(5,-18,90),(5,-5,90),(5,-5,90),(5,-8,90),(7,-11,-20),(9,-9,-85)],
 'north':[(6,-13,-90),(6,-10,-90),(5,-8,-90),(5,-21,-90),(5,-21,-90),(5,-18,-90),(5,-13,-90),(6,-13,-90)]}
PRESETS={
 'crownless-knight':('crownless-knight',{},'greatsword'),
 'dune-raider':('scavenger-v2',{'build':'light','cloth':'sand','accent':'red','cape':True},'axe'),
 'rime-sentinel':('crownless-knight',{'build':'slim','accent':'teal','cape':False},'spear'),
 'night-rogue':('scavenger-v2',{'build':'slim','cloth':'violet','accent':'teal'},'dagger'),
}
# Original native pixel head patterns. Different silhouettes and costume families.
def rows(*r):
    if len(r)!=11 or any(len(x)>13 for x in r):raise ValueError('head matrix shape')
    return [x.ljust(13,'.') for x in r]
WRAP={
 'south':rows('...JJJJJJ....','..JJHHHHJJ...','.JHHHHHHHHJ..','hJJJJJJJJJJh.','hHHHHHHHHHHh.','hHhSSSSSShHh.','hHhSKSSKShHh.','.hhDSSSSLhh..','..hDSSSLh....','...hDDDhh....','....hhhh.....'),
 'north':rows('...JJJJJJ....','..JJHHHHJJ...','.JHHHHHHHHJ..','hJJJJJJJJJJh.','hHHHHHHHHHHh.','hHhJJJJJJhHh.','hHHHHHHHHHHh.','.hhHHHHHHhh..','..hHHHhHh....','...hHHhhh....','....hhhh.....'),
 'east':rows('...JJJJJJ....','..JJHHHHJJ...','.JHHHHHHHHJ..','hJJJJJJJJJJh.','hHHHHHHHHHHh.','hHhHhSSSSSh..','hHhHhSSSKSL..','.hhHhDSSSSL..','..hHhDSSL....','...hhDDhh....','....hhhh.....')}
PLUME={
 'south':rows('.....E.......','....EEE......','...hEVEh.....','..hJJJJJh....','.hJJHHHJJh...','hJJHHHHHJJh..','hHKEEEEKHHh..','hHHKhhhKHHh..','.hHHhHhHHh...','..hHHHHHh....','...hhhhh.....'),
 'north':rows('.....E.......','....EEE......','...hEVEh.....','..hJJJJJh....','.hJJHHHJJh...','hJJHHHHHJJh..','hHHHJHHHHHh..','hHHHJHHHHHh..','.hHHHJHHHh...','..hHHHHHh....','...hhhhh.....'),
 'east':rows('....EE.......','...EVEE......','...hEEhh.....','..hJJJJJh....','.hJJHHHJJh...','hJJHHHHHJJh..','hHHHHhKEESh..','hHHHHhKhhhH..','.hHHHhHHHh...','..hHHHHHh....','...hhhhh.....')}
PRESETS['dune-raider'][1].update(head_matrices=WRAP,palette_override={'hair_dark':'#734638','hair':'#c78d53','hair_light':'#f0c88a'})
PRESETS['rime-sentinel'][1].update(head_matrices=PLUME,skin='bone',palette_override={'teal_dark':'#285663','teal':'#397e96','teal_light':'#ace7ee'})
PRESETS['night-rogue'][1].update(head='hood',cape=False)
for key,profile in [('crownless-knight','bulwark'),('dune-raider','raider'),('rime-sentinel','sentinel'),('night-rogue','rogue')]:PRESETS[key][1]['shape_profile']=profile

def combat_config(preset,overrides):
    overrides=dict(overrides);profile=overrides.pop('shape_profile','default')
    if profile not in ('default','bulwark','raider','sentinel','rogue'):raise ValueError('Unknown shape profile')
    c=config_from(preset,{**overrides,'weapon':'none'});c['shape_profile']=profile;return c
def composite(layers,size=SIZE):
    out=Image.new('RGBA',size)
    for im in layers:out.alpha_composite(im)
    return out

def outline(im,pal):
    if not im.getbbox():return im.copy()
    return PixelCanvas(im.size,pal,im).outline(mode='cross').image

def geometry(kind,grip,angle,pal,size=SIZE):
    """Shared source geometry: blade, guard, grip, pommel and material planes."""
    spec=WEAPONS[kind]; L=spec['reach']; H=spec['handle']; x,y=grip
    u=math.cos(math.radians(angle));v=math.sin(math.radians(angle))
    def pt(t,k=0):return (round(x+t*u-k*v),round(y+t*v+k*u))
    a=PixelCanvas(size,pal)
    def P(points,col):a.poly([pt(t,k) for t,k in points],col)
    def line(points,col,w=1):a.line([pt(t,k) for t,k in points],col,w)
    line([(-H,0),(L-1,0)],'wood_dark',3 if kind in ('axe','greatsword') else 2)
    line([(-H+1,-1),(min(L-1,4),-1)],'wood_light')
    if kind in ('sword','greatsword','dagger'):
        width=3 if kind=='greatsword' else 2
        P([(2,-width),(L-4,-width),(L-1,-1),(L,0),(L-3,width),(2,width)],'steel_dark')
        P([(3,-width),(L-4,-width),(L,0),(3,0)],'steel_light')
        P([(3,0),(L-2,0),(L-4,width),(3,width)],'steel')
        line([(3,0),(L-3,0)],'white')
        if kind=='greatsword':
            line([(4,1),(L-6,1)],'teal_dark');line([(5,1),(L-7,1)],'teal_light')
        P([(0,-width-1),(2,-width-1),(2,width+1),(0,width+1)],'gold_dark');line([(0,-width-1),(0,width+1)],'gold_light')
        P([(-H,-1),(-H+1,-2),(-H+2,0),(-H+1,2),(-H,-1)],'gold')
    elif kind=='axe':
        # Asymmetric broad crescent axe head with readable haft and curved edge.
        P([(L-9,-2),(L-9,-5),(L-5,-7),(L-1,-6),(L,-3),(L,0),(L-2,1),(L-6,2)],'steel_dark')
        P([(L-9,-4),(L-5,-6),(L-1,-5),(L,-3),(L-3,-1),(L-6,-1)],'steel')
        line([(L-9,-5),(L-5,-7),(L-1,-6),(L,-3),(L-2,1)],'steel_light')
        line([(L-8,-2),(L-3,-2)],'white');line([(L-8,0),(L-3,0)],'gold')
    elif kind=='spear':
        P([(L-9,0),(L-6,-3),(L-2,-2),(L,0),(L-2,2),(L-6,3)],'steel_dark')
        P([(L-9,0),(L-6,-3),(L,0)],'steel_light');line([(L-8,0),(L,0)],'white')
        line([(L-10,-2),(L-10,2)],'gold_light');line([(-H,0),(-H+3,0)],'gold')
    else:
        P([(L-8,-2),(L-5,-5),(L-1,-4),(L,0),(L-2,4),(L-6,4)],'gold_dark')
        P([(L-7,0),(L-4,-3),(L-1,0),(L-3,3)],'teal_dark')
        P([(L-7,0),(L-4,-3),(L-3,0)],'teal_light');a.dot(*pt(L-4,0),'white')
        line([(L-6,-4),(L-2,-4)],'gold_light')
    return outline(a.image,pal),pt(L),pt(-H)

def icon(kind,pal=PALETTE):
    # Same exact geometry, not a redesigned miniature. 40px accommodates long spear.
    return geometry(kind,(13,27),-45,pal,(40,40))[0]

def body_layer(im,delta=(0,0)):
    out=Image.new('RGBA',SIZE);out.alpha_composite(im,(OFFSET[0]+delta[0],OFFSET[1]+delta[1]));return out

def mirror(im):
    # x'=64-x around the declared integer anchor. All visible pixels have padding.
    a=Image.new('RGBA',SIZE);a.alpha_composite(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(1,0));return a

def arm(a,shoulder,elbow,hand,c,pal,far=False):
    cd,cm,cl=RAMPS[c['cloth']];heavy=c['build']=='heavy'
    if c['outfit']=='armor':cd,cm,cl='steel_dark','steel','steel_light'
    a.line([shoulder,elbow,hand],cd,5 if heavy else 3)
    a.line([shoulder,elbow],cm,3 if heavy else 2)
    a.line([elbow,hand],cm,2)
    a.dot(shoulder[0]-1,shoulder[1]-1,cl)
    if c['outfit']=='armor':
        x,y=shoulder;a.poly([(x-3,y-1),(x-2,y-3),(x+1,y-3),(x+3,y),(x+1,y+2),(x-2,y+2)],cd)
        a.poly([(x-2,y-2),(x+1,y-2),(x+2,y),(x-2,y)],cm);a.line([(x-2,y-2),(x,y-2)],cl)
    x,y=hand;a.rect((x-1,y-1,x+1,y+1),'shadow');a.dot(x-1,y-1,cl)

def pose(c,kind,d,i,action='attack'):
    if d not in DIRECTIONS or kind not in WEAPONS or kind=='staff' and action=='attack':raise ValueError('Unsupported direction or action/weapon')
    f='east' if d=='west' else d
    p=(EAST if f=='east' else NORTH if f=='north' else SOUTH)[i if action=='attack' else 0]
    sx,sy,hx,hy,angle,fx,fy,lx,ly,rx,ry=p
    if kind=='spear' and action=='attack':hx,hy,angle=THRUST[f][i]
    if action!='attack':
        if action not in CLIPS:raise ValueError(action)
        if kind=='spear':hx,hy,angle=THRUST[f][0]
        if kind=='staff':angle=-90
        if action=='idle':hy += [0,-1,0,1][i]
        elif action in ('walk','run'):hy += [0,1,0,-1,0,1,0,-1][i]
        elif action=='interact':fx += [0,2,3,0][i];fy += [0,-2,-3,0][i]
        else:hy += [0,-2,0][i];hx += [0,-2,0][i]
    if kind=='spear' and action=='attack' and i in (3,4):sx=3 if f=='east' else 0;sy=-2 if f=='north' else 1
    # Existing head/torso palettes, consistent actor scale. No resized sprite.
    pal={**PALETTE,**c.get('palette_override',{})}
    base=dict(c,weapon='none');act=action if action!='attack' else 'idle';j=i if action!='attack' else 0
    _,layers,old_sockets=render_v2(base,act,f,j)
    body_offset=(sx,sy) if action=='attack' else (0,0)
    if action!='attack':
        sx=old_sockets['head'][0]-16;sy=old_sockets['head'][1]-8
        hx+=sx;hy+=sy;fx+=sx;fy+=sy
    source=dict(layers);x0,y0=ANCHOR
    def xy(x,y):return (x0+x,y0+y)
    # Feet stay in contact during the main hit; use authored lunge foot positions.
    legs=PixelCanvas(SIZE,pal)
    if action=='attack' and i not in (0,7):
        for off,foot in [(-2,(lx,ly)),(2,(rx,ry))]:
            xx,yy=xy(*foot);hip=xy(sx+off,sy-8);knee=((hip[0]+xx)//2,yy-5)
            legs.line([hip,knee,(xx,yy-2)],'shadow',4)
            legs.line([hip,knee,(xx,yy-2)],'steel_dark' if c['outfit']=='armor' else 'cloth_dark',2)
            legs.line([knee,(xx,yy-3)],'steel' if c['outfit']=='armor' else 'cloth_light',1)
            toe=3 if f=='east' else 2
            legs.poly([(xx-2,yy-3),(xx+1,yy-3),(xx+toe,yy-1),(xx+toe,yy),(xx-2,yy)],'wood_dark');legs.line([(xx-1,yy-2),(xx+1,yy-2)],'wood_light')
        legim=legs.image
    else:legim=body_layer(source['legs'])
    # Use real articulated shoulder/elbow/hand points, not a rotation of the whole sprite.
    grip=xy(hx,hy);farhand=xy(fx,fy)
    w=1 if c['build']=='heavy' else -1 if c['build']=='slim' else 0
    shoulder=xy(sx+(3 if f=='east' else 5+w),sy-14)
    farsh=xy(sx-4-w,sy-14)
    def elbow(a,b,side):return ((a[0]+b[0])//2+side,(a[1]+b[1])//2+(1 if b[1]<a[1] else -1))
    far=PixelCanvas(SIZE,pal);arm(far,farsh,elbow(farsh,farhand,-1),farhand,c,pal,True)
    near=PixelCanvas(SIZE,pal);arm(near,shoulder,elbow(shoulder,grip,1),grip,c,pal)
    weapon,tip,pommel=geometry(kind,grip,angle,pal)
    # Weapon hilt is visible in the glove, while silhouette stays distinct.
    glove=PixelCanvas(SIZE,pal);gx,gy=grip;glove.rect((gx-1,gy-1,gx+1,gy+1),'shadow');glove.dot(gx-1,gy-1,'gold_light')
    # Profile-specific contour masses are separate original layers. They distinguish
    # the roles without using weapon color or the weapon silhouette as a crutch.
    shape=PixelCanvas(SIZE,pal);profile=c.get('shape_profile','default')
    def P(points,key):shape.poly([xy(sx+x,sy+y) for x,y in points],key)
    def L(points,key):shape.line([xy(sx+x,sy+y) for x,y in points],key)
    if profile=='bulwark':
        # Angular shoulder mantle, two heavy masses; back/front use the same attachment.
        P([(-7,-17),(-10,-15),(-10,-12),(-7,-11),(-5,-14)],'steel_dark')
        P([(-7,-17),(-9,-15),(-9,-14),(-6,-14)],'steel');L([(-7,-17),(-9,-15)],'steel_light')
        if f!='east':
            P([(6,-17),(9,-15),(9,-12),(6,-11),(4,-14)],'steel_dark');P([(6,-16),(8,-15),(8,-14),(5,-14)],'steel');L([(6,-16),(8,-15)],'steel_light')
    elif profile=='raider':
        # Torn wind-scarf extends behind the silhouette, not a rigid rectangle.
        t=1 if action=='attack' and i in (3,4) else 0
        P([(-4,-16),(-8,-16),(-13,-13-t),(-10,-12-t),(-13,-10-t),(-7,-11),(-3,-14)],'red_dark')
        P([(-5,-16),(-8,-16),(-12,-13-t),(-8,-13),(-4,-14)],'red');L([(-8,-16),(-11,-14-t)],'red_light')
    elif profile=='sentinel':
        # Tall narrow ice plume and pointed rear tabard distinguish the sentinel.
        P([(-2,-27),(-1,-31),(1,-32),(3,-29),(2,-25)],'teal_dark');P([(-1,-30),(1,-32),(2,-29),(0,-27)],'teal_light')
        P([(-3,-8),(2,-8),(3,-4),(0,-1),(-3,-4)],'teal_dark');L([(-2,-8),(-1,-3)],'teal')
    elif profile=='rogue':
        # Pointed hood and asymmetrical short mantle, kept distinct from plate armor.
        P([(-5,-21),(-9,-18),(-10,-13),(-6,-10),(-7,-14),(-3,-17)],'violet_dark')
        P([(-5,-20),(-8,-17),(-9,-14),(-6,-15)],'violet');L([(-6,-19),(-8,-17)],'violet_light')
    # Stable layer slots: back weapon during windup, front weapon at strike.
    backweapon=(action=='attack' and i in (1,2) and f=='east') or f=='north' and action=='attack' and i in (3,4)
    blank=Image.new('RGBA',SIZE)
    parts=[('cape',body_layer(source['cape'],body_offset)),('legs',legim),('far-arm',far.image),('back-weapon',weapon if backweapon else blank),('torso',body_layer(source['torso'],body_offset)),('profile',shape.image),('head',body_layer(source['head'],body_offset)),('neck',body_layer(source['neck'],body_offset)),('accessory',body_layer(source['accessory'],body_offset)),('near-arm',near.image),('front-weapon',weapon if not backweapon else blank),('grip',glove.image)]
    if d=='west':weapon=mirror(weapon);parts=[(k,mirror(im)) for k,im in parts];grip=(64-grip[0],grip[1]);tip=(64-tip[0],tip[1]);pommel=(64-pommel[0],pommel[1]);shoulder=(64-shoulder[0],shoulder[1])
    body=composite([im for k,im in parts if k not in ('back-weapon','front-weapon')]);body_ink=outline(body,pal)
    ink=Image.new('RGBA',SIZE,pal['ink']);ink.putalpha(body_ink.getchannel('A'))
    named=[('ink',ink)]+parts
    final=composite([im for _,im in named])
    return final,named,{'hand_main':list(grip),'weapon_tip':list(tip),'weapon_pommel':list(pommel),'shoulder':list(shoulder)},weapon

def sweep(prev,now,next_,kind,pal,phase):
    """Original native-pixel swept blade ribbons, separated from actor/hit logic.
    Interpolate grip and tip path on a circular arc; no glow or baked hit sparks.
    """
    a=PixelCanvas(SIZE,pal)
    if phase not in (3,4):return a.image
    p,q=prev,now
    g0,g1=p['hand_main'],q['hand_main'];t0,t1=p['weapon_tip'],q['weapon_tip']
    if kind=='spear':
        # Straight streak offset from the shaft, not a crescent.
        dx=t1[0]-g1[0];dy=t1[1]-g1[1];r=math.hypot(dx,dy);nx,ny=-dy/r,dx/r
        for k,cl in [(3,'fx_edge'),(-3,'fx_mid')]:
            pts=[(round(t0[0]+nx*k),round(t0[1]+ny*k)),(round(t1[0]+nx*k),round(t1[1]+ny*k))]
            if pts[0]!=pts[1]:a.line(pts,cl)
        return a.image
    a0=math.atan2(t0[1]-g0[1],t0[0]-g0[0]);a1=math.atan2(t1[1]-g1[1],t1[0]-g1[0]);diff=(a1-a0+math.pi)%(2*math.pi)-math.pi
    L=WEAPONS[kind]['reach'];outer=[];inner=[];edge=[]
    for n in range(13):
        u=n/12;g=(g0[0]*(1-u)+g1[0]*u,g0[1]*(1-u)+g1[1]*u);ang=a0+diff*u
        # Thin taper on the trailing end, fuller accent near the active tip.
        R=L+1; thickness=1+3*math.sin(math.pi*u)
        if phase==4:thickness*=.55
        def point(r):return (round(g[0]+r*math.cos(ang)),round(g[1]+r*math.sin(ang)))
        outer.append(point(R));inner.append(point(R-thickness));edge.append(point(R-1))
    a.poly(outer+inner[::-1],'fx_mid' if phase==3 else 'fx_dark');a.line(outer,'fx_edge' if phase==3 else 'fx_mid')
    if phase==3:a.line(edge[6:],'fx_core')
    return a.image

def build_clip(c,kind,d,action):
    ds=CLIPS[action]
    frames=[pose(c,kind,d,i,action) for i in range(len(ds))];fx=[]
    for i in range(len(ds)):
        fx.append(sweep(frames[max(0,i-1)][2],frames[i][2],frames[min(len(ds)-1,i+1)][2],kind,{**PALETTE,**c.get('palette_override',{})},i) if action=='attack' else Image.new('RGBA',SIZE))
    return frames,fx,ds

def export(preset,overrides,kind,out,name=None,actions=tuple(CLIPS),directions=DIRECTIONS):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);name=name or preset
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}',name):raise ValueError('Invalid ID')
    c=combat_config(preset,overrides);pal={**PALETTE,**c.get('palette_override',{})}
    config={'preset':preset,'overrides':overrides,'weapon':kind,'actions':list(actions),'directions':list(directions),'id':name}
    (out/f'{name}-config.json').write_text(json.dumps(config,indent=2)+'\n')
    pose(c,kind,'south',0,'idle')[0].save(out/f'{name}.png');icon(kind,pal).save(out/f'{name}-weapon.png')
    rec={'id':name,'kind':'character','file':f'{name}.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':f'{name}-config.json','clips':[],'required_clips':[],'palette':sorted(set(pal.values()))}
    for d in directions:
        for action in actions:
            frames,fx,ds=build_clip(c,kind,d,action);ims=[f[0] for f in frames];sockets=[f[2] for f in frames]
            path=out/f'{name}-{action}-{d}.png';meta=write_sheet(ims,path,ds,anchor=ANCHOR,clip_id=action,direction=d,loop=action in ('idle','walk','run'),sockets=sockets)
            ls=[]
            for k,(lname,_) in enumerate(frames[0][1]):
                lp=path.with_name(path.stem+f'.layer-{lname}.png');sheet=Image.new('RGBA',(SIZE[0]*len(ds),SIZE[1]))
                for j,fr in enumerate(frames):sheet.paste(fr[1][k][1],(j*SIZE[0],0))
                sheet.save(lp);ls.append({'id':lname,'file':lp.name})
            meta['layer_order']=ls
            if action=='attack':
                fpath=path.with_name(path.stem+'.fx.png');sheet=Image.new('RGBA',(SIZE[0]*len(ds),SIZE[1]))
                for j,im in enumerate(fx):sheet.paste(im,(j*SIZE[0],0))
                sheet.save(fpath);meta.update(phases=list(PHASES),events=[{'frame':3,'type':'impact_window_start'},{'frame':4,'type':'impact_window_end'}],hitstop_hint_ms=45,fx_sheet=fpath.name,weapon=kind,weapon_reach_px=WEAPONS[kind]['reach'])
                write_gif([composite([v,im]) for im,v in zip(ims,fx)],path.with_suffix('.gif'),ds,scale=4,background='#454f51')
                write_gif(ims,path.with_name(path.stem+'-no-fx.gif'),ds,scale=4,background='#454f51')
            path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n');rec['clips'].append(path.with_suffix('.json').name);rec['required_clips'].append({'id':action,'direction':d})
    return rec

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--preset',choices=PRESETS,default='crownless-knight');p.add_argument('--config',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--attack-only',action='store_true');a=p.parse_args();preset,c,kind=PRESETS[a.preset];name=a.preset
    actions=('attack',) if a.attack_only else tuple(CLIPS);directions=DIRECTIONS
    if a.config:
        v=json.loads(a.config.read_text());preset=v['preset'];c=v.get('overrides',{});kind=v['weapon'];name=v.get('id',name);directions=tuple(v.get('directions',DIRECTIONS));actions=('attack',) if a.attack_only else tuple(v.get('actions',CLIPS))
    if kind=='staff' and 'attack' in actions:raise ValueError('Staff geometry is supported; author a casting clip or request non-attack actions explicitly.')
    rec=export(preset,c,kind,a.out,name,actions=actions,directions=directions);(a.out/'manifest.json').write_text(json.dumps({'schema_version':1,'alpha_policy':'binary','palette':sorted(set(PALETTE.values())),'assets':[rec]},indent=2)+'\n')
