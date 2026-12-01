#!/usr/bin/env python3
"""Native 32px articulated character reference rig. Original, CPU-only.
The small catalog is a starting point, not a general anatomy or art generator.
Layer sheets have identical frame rectangles, and can be recomposed exactly.
"""
import argparse, json, re, math
from pathlib import Path
from PIL import Image, ImageDraw
from pixelkit import PixelCanvas, write_sheet, write_gif, pixel_preview
ROOT=Path(__file__).resolve().parents[1]
PALETTE=json.loads((ROOT/'assets/palette.json').read_text())
PALETTE.update(bone_dark='#8d8c8b',bone='#c1c5b2',bone_light='#f0e8cf',ice='#9ce9de',amber='#f2bb69',rust='#a45340',copper='#d58b5a')
DIRECTIONS=('south','north','east','west')
SIZE=(32,32); ANCHOR=(16,29)
ACTIONS={
    'idle':([240,180,220,200],True),
    'walk':([100]*8,True),
    'run':([75]*6,True),
    'attack':([110,90,75,55,100,160],False),
    'interact':([140,100,220,140],False),
    'hurt':([90,110,170],False),
}
PRESETS={
 'scavenger-v2':dict(head='swept',outfit='coat',weapon='lantern',build='light',skin='warm',cloth='moss',cape=False,accent='red'),
 'crownless-knight':dict(head='crown',outfit='armor',weapon='sword',build='heavy',skin='bone',cloth='steel',cape=True,accent='teal'),
 'dune-oracle':dict(head='hood',outfit='robe',weapon='staff',build='slim',skin='deep',cloth='sand',cape=False,accent='violet'),
}
RAMPS={
 'warm':('skin_dark','skin','skin_light'),'bone':('bone_dark','bone','bone_light'), 'deep':('wood_dark','wood','copper'),
 'moss':('green_dark','green','green_light'),'steel':('steel_dark','steel','steel_light'), 'sand':('wood_dark','wood_light','gold_light'),
 'red':('red_dark','red','red_light'),'teal':('teal_dark','teal','teal_light'),'violet':('violet_dark','violet','violet_light'),
}
# Carefully authored local pixel clusters. '.' is transparent; H/h/J hair or helm,
# D/S/L face shadow/mid/light, K ink, E accent, V highlight, A/a crown metal.
# Different front/back/profile shapes; west is explicitly derived from east.
HEADS={
'swept':{
'south':[
'....hhhh.....','..hhJJJhh....','.hJJJJJhhh...','.hJJhhhHHhh..','hJJhhSSHHhh..','hHhSSSSSHHh..','hHhSKSSKSh...','.hDSSSSSSL...','..DSSSSSL....','...DDLLD.....','....DD.......'],
'north':[
'....hhhh.....','..hhJJJhh....','.hJJJJJhhh...','.hJJhhhHHhh..','hJJhhhHHHhh..','hHhHHHHHHHh..','hHHHHHhHHHh..','.hHHHHhHHh...','..hhHhhHh....','...hDDhh.....','....DD.......'],
'east':[
'....hhhh.....','..hhJJJhh....','.hJJJJJhhh...','.hJJhhhHHhh..','hJJhhSSSHHh..','hHhHhSSSSSh..','hHhHhSSSKSL..','.hHhDSSSSSL..','..hhDSSSLL...','...hDDLLD....','....DD.......']},
'crown':{
'south':[
'..A...A...A..','..AA..AA.Aa..','..aAAAAAAa...','.hhAAaaAAhh..','.hJJJJJJJJh..','hJJHHHHHHHhh.','hHKESSEKHhh..','hHSDSSDShHh..','.hHSDDShHh...','..hHhHhh.....','...hDDh......'],
'north':[
'..A...A...A..','..AA..AA.Aa..','..aAAAAAAa...','.hhAAaaAAhh..','.hJJJJJJJJh..','hJJHHHHHHHhh.','hHHHJHHHHHh..','hHHHJHHHHHh..','.hHHJHHHhh...','..hhJhhh.....','...hDDh......'],
'east':[
'..A...A......','..AA..AA.A...','..aAAAAAAA...','.hhAAaaAAhh..','.hJJJJJJJJh..','hJJHHHHHHHhh.','hHHJHHKEEShh.','hHHJHhDSSLh..','.hHHhDDSSDh..','..hhHhDDh....','...hDDh......']},
'hood':{
'south':[
'.....hh......','....hJJh.....','...hJJJJh....','..hJJJHHhh...','.hJJhDDHhh...','.hJhDSSSHhh..','hJhDSKSKHhh..','hHhDSSSLHhh..','hHHhDLLHHhh..','.hHHhhhHhh...','..hhDDhh.....'],
'north':[
'.....hh......','....hJJh.....','...hJJJJh....','..hJJJHHhh...','.hJJHHHHHhh..','.hJHHJHHHhh..','hJHHHJHHHhh..','hHHHHJHHHhh..','hHHHHHHHHhh..','.hHHHHHHhh...','..hhDDhh.....'],
'east':[
'.....hh......','....hJJh.....','...hJJJJh....','..hJJJHHhh...','.hJJHHhDDh...','.hJHHhDSSSh..','hJHHhDSSKSL..','hHHHhDSSSSL..','hHHHHhDLLDh..','.hHHHHhhhh...','..hhDDhh.....']},
}

def config_from(preset='scavenger-v2',custom=None):
    if preset not in PRESETS: raise ValueError('Unknown preset')
    c=dict(PRESETS[preset]); c.update(custom or {})
    allowed={'head':set(HEADS),'outfit':{'coat','armor','robe'},'weapon':{'none','lantern','sword','staff','dagger','axe'},'build':{'light','slim','heavy'},'skin':{'warm','bone','deep'},'cloth':{'moss','steel','sand','red','teal','violet'},'accent':{'red','teal','violet','sand'}}
    for k,v in c.items():
        if k in allowed and v not in allowed[k]: raise ValueError(f'Unsupported {k}: {v}')
        if k not in allowed and k not in ('cape','head_matrices','palette_override'): raise ValueError(f'Unknown configuration field {k}')
    if type(c['cape']) is not bool: raise ValueError('cape must be boolean')
    if 'head_matrices' in c:
        if not isinstance(c['head_matrices'],dict):raise ValueError('Head matrices must be an object')
        for k,rows in c['head_matrices'].items():
            if k not in ('south','north','east') or len(rows)!=11 or any(len(r)!=13 or set(r)-set('.HhJDSLKEVAa') for r in rows):raise ValueError('Head matrices must be 13x11 and use the documented legend')
    if 'palette_override' in c and (not isinstance(c['palette_override'],dict) or set(c['palette_override'])-set(PALETTE)):
        raise ValueError('Palette overrides must replace known semantic colors')
    return c

def render(c, action='idle', direction='south', frame=0):
    if action not in ACTIONS or direction not in DIRECTIONS:raise ValueError('Unknown action/direction')
    durations,_=ACTIONS[action]
    if type(frame)!=int or not 0<=frame<len(durations):raise ValueError('Invalid frame')
    palette={**PALETTE,**c.get('palette_override',{})}
    west=direction=='west'; facing='east' if west else direction; side=facing=='east'; back=facing=='north'
    cd,cm,cl=RAMPS[c['cloth']];ad,am,al=RAMPS[c['accent']];sd,sm,sl=RAMPS[c['skin']]
    w=1 if c['build']=='heavy' else -1 if c['build']=='slim' else 0
    # Pose tables specify visible limb motion and contacts. Every frame stays on its native canvas.
    stride=([0,1,2,1,0,-1,-2,-1][frame] if action=='walk' else [0,2,3,0,-2,-3][frame] if action=='run' else 0)
    rise=([0,0,-1,-1,0,0,-1,-1][frame] if action=='walk' else [0,-1,-1,0,-1,-1][frame] if action=='run' else [0,0,-1,0][frame] if action=='idle' else [0,0,-1,-1,0,0][frame] if action=='attack' else [0,1,1,0][frame] if action=='interact' else [0,-1,0][frame])
    lean=([0,-1,-1,1,2,0][frame] if action=='attack' else [0,1,1,0][frame] if action=='interact' else [-1,-1,0][frame] if action=='hurt' else 0)
    tx=16+(lean if side else int(lean/2));ty=rise
    layers=[]
    def new(name):
        a=PixelCanvas(SIZE,palette);layers.append((name,a));return a
    def tr(x,y):return (tx+x,y+ty)
    def poly(a,pts,key):a.poly([tr(x,y) for x,y in pts],key)
    def rect(a,x,y,X,Y,key):a.rect((*tr(x,y),*tr(X,Y)),key)
    def line(a,pts,key,width=1):a.line([tr(x,y) for x,y in pts],key,width)
    # back layer: cape geometry follows the shoulders, not the foot contact.
    a=new('cape')
    if c['cape']:
        tail=1 if stride>0 else -1 if stride<0 else 0
        poly(a,[(-5-w,12),(5+w,12),(7,21),(8+tail,25),(3,24),(2,26),(-3,24),(-7+tail,25),(-6,20)],ad)
        poly(a,[(-4,14),(0,14),(1+tail,24),(-2,23),(-4,24)],am)
        line(a,[(-4,15),(-3,21),(-4,23)],al)
    # legs: stepped heel/toe clusters, fixed foot datum; side view has fore/aft travel.
    a=new('legs')
    if side:
        legspec=[(-2-stride,27-max(0,-stride)),(1+stride,27-max(0,stride))]
    else:
        legspec=[(-3-w,27-max(0,stride)),(3+w,27-max(0,-stride))]
    if action=='attack' and frame in (3,4):legspec=[(-4-w,27),(4+w,27)]
    for i,(ox,fy) in enumerate(legspec):
        x=16+ox; hip=(tx+(-2 if i==0 else 2),21+ty)
        a.line([hip,(x,fy-2)],'shadow',3)
        a.line([(hip[0],hip[1]+1),(x,fy-3)],'cloth_dark',2)
        if c['outfit']=='armor':a.rect((x-1,fy-3,x+1,fy-2),'steel_dark');a.dot(x-1,fy-3,'steel')
        if side:a.poly([(x-2,fy-1),(x+1,fy-1),(x+2,fy),(x+2,fy+1),(x-2,fy+1)],'wood_dark');a.line([(x-1,fy-1),(x+1,fy-1)],'wood')
        else:a.poly([(x-2,fy-1),(x+1,fy-1),(x+2,fy),(x+1,fy+1),(x-2,fy+1)],'wood_dark');a.line([(x-1,fy-1),(x,fy-1)],'wood_light')
    # far arm and off-hand socket
    a=new('far-arm'); far_sh=(tx-5-w,15+ty);far_hand=(tx-6-w+(1 if side else 0),20+ty+(1 if stride>0 else -1 if stride<0 else 0));
    if action=='interact':far_hand=(tx-4,19+ty)
    if action=='idle':far_hand=(far_hand[0],far_hand[1]+[0,-1,0,1][frame])
    def limb(canvas,shoulder,hand,far=False):
        sx,sy=shoulder;hx,hy=hand;elbow=((sx+hx)//2+(0 if far else 1),(sy+hy)//2)
        canvas.line([shoulder,elbow,hand],cd,4 if c['build']=='heavy' else 3)
        canvas.line([shoulder,elbow],cm,2)
        canvas.line([(sx-1,sy),(elbow[0]-1,elbow[1])],cl)
        if c['outfit']=='armor':canvas.rect((sx-2,sy-1,sx+1,sy+1),'steel_dark');canvas.line([(sx-1,sy-1),(sx+1,sy-1)],'steel_light')
        canvas.rect((hx-1,hy-1,hx+1,hy+1),'shadow');canvas.dot(hx-1,hy-1,'steel' if c['outfit']=='armor' else 'wood_light')
    limb(a,far_sh,far_hand,True)
    # torso: separate clothing geometry and material cluster details.
    a=new('torso')
    if c['outfit']=='armor':
        poly(a,[(-5-w,12),(4+w,12),(6+w,15),(4+w,21),(-4-w,21),(-6-w,15)],'steel_dark')
        poly(a,[(-5-w,13),(4+w,13),(5+w,15),(2,19),(-3,19),(-5-w,16)],'steel')
        poly(a,[(-5-w,13),(-1,13),(0,16),(-3,18),(-5,16)],'steel_light')
        line(a,[(-2,19),(3,18),(4+w,15)],'shadow');rect(a,-4,20,4,21,'gold_dark');rect(a,-1,20,1,21,'gold')
        # asymmetric broken shoulder plate
        poly(a,[(-7-w,14),(-5-w,12),(-3,13),(-4,16),(-7-w,16)],'steel');line(a,[(-7-w,14),(-5-w,13),(-4,13)],'steel_light')
        line(a,[(3,14),(1,16),(2,17)],'shadow');line(a,[(2,17),(3,17)],'teal_light')
    elif c['outfit']=='robe':
        poly(a,[(-4,12),(4,12),(5+w,16),(4,20),(7,25),(3,26),(0,24),(-4,26),(-6,24),(-4,19),(-5+w,15)],cd)
        poly(a,[(-3,13),(3,13),(4,17),(2,19),(4,24),(1,24),(0,22),(-3,25),(-5,24),(-3,19),(-4,15)],cm)
        line(a,[(-3,14),(-2,19),(-4,24)],cl);line(a,[(3,17),(2,20),(4,24)],cd)
        rect(a,-4,18,4,19,ad);rect(a,-1,18,1,19,'gold');line(a,[(0,20),(0,22)],al)
    else:
        poly(a,[(-5-w,12),(4+w,12),(6+w,16),(4,21),(6,24),(1,25),(0,22),(-3,25),(-6,23),(-4,19),(-6,15)],cd)
        poly(a,[(-5,13),(-1,13),(2,16),(0,20),(-2,23),(-5,23),(-3,18),(-5,16)],cm)
        poly(a,[(-5,13),(-2,13),(0,15),(-4,17),(-5,16)],cl)
        poly(a,[(2,16),(4,15),(4,20),(5,23),(2,24),(1,20)],cm)
        line(a,[(4,14),(1,17),(-3,20)],'wood_dark',2);line(a,[(3,14),(1,16),(-2,19)],'wood_light')
        rect(a,-4,20,4,21,'wood_dark');rect(a,-1,20,0,21,'gold')
    if back:
        # back-specific garment seam, roll, or cape folds; no front buckle.
        poly(a,[(-4-w,13),(4+w,13),(5,16),(3,21),(-4,21),(-5,16)],ad if c['cape'] else cd)
        poly(a,[(-3,14),(2,14),(3,18),(2,21),(-3,21),(-4,17)],am if c['cape'] else cm)
        line(a,[(-3,14),(-3,20)],al if c['cape'] else cl)
        if c['outfit']=='coat':rect(a,-3,15,3,19,'wood_dark');rect(a,-2,15,2,18,'wood');line(a,[(-2,15),(2,15)],'wood_light')
    # face/hair/helmet: editable hand-authored local patches, not polygon approximation.
    a=new('head'); rows=c.get('head_matrices',{}).get(facing,HEADS[c['head']][facing]);
    hd,hm,hl=('hair_dark','hair','hair_light') if c['head']=='swept' else ('steel_dark','steel','steel_light') if c['head']=='crown' else (cd,cm,cl)
    legend={'h':hd,'H':hm,'J':hl,'D':sd,'S':sm,'L':sl,'K':'ink','E':al,'V':'white','A':'gold','a':'gold_dark'}
    a.matrix(rows,legend,(tx-6,3+ty));
    # single deliberate blink in idle; do not blink skull visor.
    if action=='idle' and frame==2 and not back and c['head']!='crown':
        for yy,row in enumerate(rows):
            for xx,s in enumerate(row):
                if s=='K':a.dot(tx-6+xx,3+ty+yy,sd)
    # scarf or neck wrap front/back; distinct tail follows locomotion.
    a=new('neck')
    if c['outfit']!='armor':
        poly(a,[(-4,12),(4,12),(5,14),(1,16),(-3,15),(-5,14)],ad)
        line(a,[(-4,13),(0,14),(3,13)],am);a.dot(*tr(-3,13),al)
        if c['outfit']=='coat' and back:poly(a,[(2,14),(4,14),(5+(1 if stride>0 else 0),18),(2,17)],am)
    # main hand positions and blade angles. Explicit per-facing attack poses.
    ns=(tx+(4 if side else 5+w),15+ty)
    grip=(tx+(5 if side else 6+w),20+ty+(-1 if stride>0 else 1 if stride<0 else 0))
    vec=(0,-1) if c['weapon']=='staff' else (1,1)
    if back:vec=(1,-1)
    if c['weapon']=='staff':
        grip=(25,20+ty+(-1 if stride>0 else 0));vec=(0,-1)
    if c['weapon']=='lantern':vec=(0,1)
    if action=='idle':grip=(grip[0],grip[1]+[0,1,0,-1][frame])
    if action=='attack':
        if side:grips=[(20,20),(19,18),(21,16),(22,18),(22,20),(21,20)];vectors=[(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1)]
        elif back:grips=[(22,18),(20,16),(19,14),(19,12),(22,15),(22,19)];vectors=[(1,0),(1,-1),(0,-1),(-1,-1),(0,-1),(1,-1)]
        else:grips=[(22,19),(21,17),(20,16),(20,20),(22,21),(22,20)];vectors=[(1,-1),(0,-1),(-1,-1),(-1,1),(1,0),(1,1)]
        grip=grips[frame];vec=vectors[frame]
    if action=='interact':grip=(tx+(5 if side else 4),[20,22,22,20][frame]);vec=(0,-1) if c['weapon']=='staff' else (0,1)
    if action=='hurt':grip=(tx+5,19+ty)
    a=new('weapon')
    draw_weapon(a,c['weapon'],grip,vec,c['accent'])
    a=new('near-arm');limb(a,ns,grip)
    # Held item shaft passes over glove for a visibly connected grip, but not entire hand.
    if c['weapon'] in ('sword','staff','axe','dagger'):a.dot(grip[0],grip[1],'wood_light')
    a=new('accessory')
    if c['outfit']=='coat' and not back and not side:
        poly(a,[(-7,19),(-4,19),(-3,21),(-4,25),(-7,24),(-8,22)],'wood_dark');rect(a,-7,20,-5,22,'wood');line(a,[(-7,20),(-5,20)],'wood_light');a.dot(*tr(-6,22),'gold')
    if c['outfit']=='armor' and not back:
        a.dot(*tr(-4,18),'gold');a.dot(*tr(3,18),'gold_dark')
    sockets={'hand_main':list(grip),'hand_off':list(far_hand),'head':[tx,8+ty],'back':[tx,16+ty],'effect_origin':list(grip)}
    # Mirror the complete actual layers and sockets, preserving anatomical hand selection.
    if west:
        layers=[(n,l.flip()) for n,l in layers];sockets={k:[31-v[0],v[1]] for k,v in sockets.items()}
    raw=PixelCanvas(SIZE,palette)
    for _,l in layers:raw.composite(l)
    out=PixelCanvas(SIZE,palette,raw.image).outline(mode='cross')
    # Exact compositing contract: derive a background ink layer from the final alpha.
    ink=Image.new('RGBA',SIZE,palette['ink']);ink.putalpha(out.image.getchannel('A'))
    named=[('ink',ink)]+[(n,l.image) for n,l in layers]
    return out.image,named,sockets


def draw_weapon(a,kind,grip,vec,accent):
    if kind=='none':return
    x,y=grip;dx,dy=vec;ad,am,al=RAMPS[accent]
    if kind=='lantern':
        # hanging lantern does not change its gravity orientation during hand motion
        a.line([(x,y),(x,y+2)],'gold_dark');a.rect((x-2,y+2,x+2,y+6),'shadow');a.rect((x-1,y+3,x+1,y+5),'gold');a.rect((x-1,y+3,x,y+4),'gold_light');a.line([(x-2,y+6),(x+2,y+6)],'steel_dark');return
    length={'sword':7,'dagger':4,'staff':7,'axe':5}[kind]
    # Same length in every pose; diagonal projection is rounded onto native pixels.
    norm=math.hypot(dx,dy);ux,uy=dx/norm,dy/norm;px,py=-uy,ux
    def pt(t,k=0):return (round(x+ux*t+px*k),round(y+uy*t+py*k))
    handle=-4 if kind=='staff' else -2
    a.line([pt(handle),pt(length)],'wood_dark',2);a.line([pt(handle+1),pt(length-1)],'wood_light')
    if kind in ('sword','dagger'):
        a.poly([pt(1,-1),pt(length-1,-1),pt(length),pt(length-1,1),pt(1,1)],'steel_dark')
        a.poly([pt(1,0),pt(length-1,0),pt(length)],'steel_light');a.line([pt(1,1),pt(length-1,1)],'steel')
        a.line([pt(0,-2),pt(0,2)],'gold');a.dot(*pt(0,-1),'gold_light')
    elif kind=='axe':
        a.poly([pt(length-2,-1),pt(length-2,-2),pt(length,-2),pt(length,1),pt(length-1,2),pt(length-3,1)],'steel_dark')
        a.line([pt(length,-1),pt(length,0),pt(length-1,1)],'steel_light');a.dot(*pt(length-1,0),'steel')
    else:
        a.poly([pt(length-2),pt(length-1,-1),pt(length),pt(length-1,1)],ad);a.dot(*pt(length-1),al);a.dot(*pt(length-2),am)


def export(preset, config, out, *, layers=False, gifs=False, name=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);name=name or preset
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}',name):raise ValueError('Invalid asset ID')
    (out/f'{name}-config.json').write_text(json.dumps({'preset':preset,'overrides':config},indent=2)+'\n')
    c=config_from(preset,config);im,_,_=render(c);im.save(out/f'{name}.png');pixel_preview(im,6,'#65736b').save(out/f'{name}-preview.png')
    record={'id':name,'kind':'character','file':f'{name}.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':f'{name}-config.json','clips':[], 'required_clips':[{'id':act,'direction':d} for d in DIRECTIONS for act in ACTIONS], 'palette':sorted(set({**PALETTE,**c.get('palette_override',{})}.values()))}
    for d in DIRECTIONS:
        for act,(ds,loop) in ACTIONS.items():
            rendered=[render(c,act,d,i) for i in range(len(ds))];frames=[r[0] for r in rendered];sockets=[r[2] for r in rendered]
            path=out/f'{name}-{act}-{d}.png';meta=write_sheet(frames,path,ds,cols=len(ds),anchor=ANCHOR,clip_id=act,direction=d,loop=loop,sockets=sockets)
            if act=='attack':meta['events']=[{'frame':3,'type':'impact_window_start'},{'frame':4,'type':'impact_window_end'}]
            if layers:
                ls=[]
                for idx,(lname,_) in enumerate(rendered[0][1]):
                    layerpath=out/f'{name}-{act}-{d}.layer-{lname}.png';sheet=Image.new('RGBA',(32*len(ds),32))
                    for i,r in enumerate(rendered):sheet.paste(r[1][idx][1],(i*32,0))
                    sheet.save(layerpath);ls.append({'id':lname,'file':layerpath.name})
                meta['layer_order']=ls
            path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n');record['clips'].append(path.with_suffix('.json').name)
            if gifs:write_gif(frames,path.with_suffix('.gif'),ds,scale=4,background='#65736b')
    return record


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--preset',choices=PRESETS,default='scavenger-v2');p.add_argument('--config',type=Path,help='JSON object of overrides, or saved preset/overrides record');p.add_argument('--out',type=Path,required=True);p.add_argument('--id');p.add_argument('--layers',action='store_true');p.add_argument('--gifs',action='store_true');a=p.parse_args()
    c=json.loads(a.config.read_text()) if a.config else {};preset=a.preset
    if 'preset' in c:preset,c=c['preset'],c.get('overrides',{})
    r=export(preset,c,a.out,layers=a.layers,gifs=a.gifs,name=a.id);(a.out/'manifest.json').write_text(json.dumps({'schema_version':1,'alpha_policy':'binary','style':'outlined-adventure-v2','palette':sorted(set(PALETTE.values())),'assets':[r]},indent=2)+'\n')
    print(f'Created {r["id"]}: {len(r["clips"])} directional sheets')
if __name__=='__main__':main()
