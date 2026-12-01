#!/usr/bin/env python3
"""Native-grid, authored side-view mage, shield and bow studies.
No external assets or image model. Mechanics are local benchmark heuristics.
"""
import argparse, json, math
from pathlib import Path
from copy import deepcopy
from PIL import Image, ImageDraw
from pixelkit import PixelCanvas, write_sheet, rgba
from audit import audit

SIZE=(80,64); ANCHOR=(30,47)
PAL={'ink':'#211f2b','shade':'#353747','steel0':'#414c5c','steel1':'#687d8b','steel2':'#9eafb8','steel3':'#dce6db',
     'skin0':'#a76d58','skin1':'#dcaa79','skin2':'#f3d29b','hair':'#d9b06b',
     'brown0':'#50383c','brown1':'#91604c','brown2':'#c88c5d','gold0':'#99633c','gold1':'#e7b86e','gold2':'#f5dfa0',
     'green0':'#2c493f','green1':'#4a7860','green2':'#80a779','green3':'#b5cf96',
     'purple0':'#453755','purple1':'#66517b','purple2':'#9a80b1','purple3':'#c0a9d2',
     'red0':'#593a46','red1':'#a05258','red2':'#cd8071','gem0':'#487c9e','gem1':'#76cbd3','gem2':'#e2fff0','string':'#cebda1'}

def P(q):return (ANCHOR[0]+q[0],ANCHOR[1]+q[1])
def A(a,x,y):return (a[0]+x,a[1]+y)
def C():return PixelCanvas(SIZE,PAL)
def poly(c,pts,col,edge=None):c.poly([P(p) for p in pts],col,edge)
def line(c,pts,col,width=1):c.line([P(p) for p in pts],col,width)
def rect(c,a,b,col,edge=None):c.rect((*P(a),*P(b)),col,edge)
def dot(c,p,col):c.dot(*P(p),col)
def blank():return Image.new('RGBA',SIZE)
def comp(layers):
    im=blank()
    for _,l in layers:im.alpha_composite(l)
    return im

def pose(phase,ms,t,h,feet,near,far,ne,fe,**kw):
    return dict(phase=phase,ms=ms,top=t,hip=h,feet=feet,near=near,far=far,ne=ne,fe=fe,**kw)
# Each pose explicitly changes the body and arm endpoints. Positive screen y is down.
M=[
 pose('ready',180,(0,-17),(0,-7),(-3,4),(6,-13),(-8,-14),(5,-11),(-5,-12),open=False),
 pose('gather',125,(-1,-17),(-1,-7),(-3,4),(6,-16),(-8,-14),(3,-13),(-5,-12),open=False),
 pose('charge',180,(-2,-18),(-1,-7),(-3,4),(8,-21),(-8,-15),(3,-17),(-5,-13),open=True),
 pose('aim',95,(0,-18),(0,-7),(-3,5),(10,-18),(-8,-14),(5,-17),(-5,-12),open=True),
 pose('cast',70,(2,-17),(1,-7),(-3,6),(13,-16),(-7,-14),(8,-16),(-3,-12),open=True),
 pose('follow',110,(3,-16),(1,-7),(-3,6),(12,-12),(-7,-14),(8,-14),(-3,-12),open=True),
 pose('settle',150,(1,-16),(0,-7),(-3,5),(8,-10),(-8,-14),(5,-12),(-5,-12),open=False),
 pose('recover',100,(0,-17),(0,-7),(-3,4),(6,-11),(-8,-14),(4,-11),(-5,-12),open=False),
]
M.append(deepcopy(M[0]))
S=[
 pose('ready',180,(0,-17),(0,-7),(-4,5),(9,-11),(-7,-10),(5,-12),(-4,-13)),
 pose('raise',120,(-1,-17),(-1,-7),(-4,5),(9,-15),(-7,-11),(4,-15),(-4,-13)),
 pose('guard',180,(-1,-18),(-1,-7),(-4,5),(9,-19),(-7,-10),(4,-17),(-4,-13)),
 pose('block',70,(-3,-17),(-2,-7),(-5,5),(7,-18),(-9,-10),(3,-16),(-6,-13)),
 pose('brace',130,(-2,-16),(-1,-7),(-5,5),(8,-17),(-8,-10),(3,-15),(-5,-12)),
 pose('bash',70,(3,-16),(1,-6),(-4,8),(15,-16),(-4,-12),(9,-16),(-2,-13)),
 pose('follow',100,(4,-15),(2,-6),(-4,9),(14,-13),(-3,-10),(9,-14),(-1,-12)),
 pose('lower',140,(1,-16),(1,-7),(-4,6),(10,-11),(-6,-10),(6,-13),(-3,-13)),
]
S.append(deepcopy(S[0]))
# Bow grip is far hand; near hand draws the string. The arrow nock follows
# the draw hand until release, after which a separate projectile event fires.
B=[
 pose('ready',180,(0,-17),(0,-7),(-4,4),(3,-10),(9,-13),(3,-12),(5,-15),draw=0,nocked=False),
 pose('nock',120,(0,-17),(0,-7),(-4,4),(4,-14),(11,-13),(1,-13),(6,-15),draw=7,nocked=True),
 pose('raise',120,(0,-17),(0,-7),(-4,4),(5,-18),(13,-17),(1,-14),(8,-17),draw=8,nocked=True),
 pose('draw',145,(-1,-17),(-1,-7),(-4,4),(3,-18),(13,-17),(-4,-15),(7,-17),draw=10,nocked=True),
 pose('aim',220,(-1,-17),(-1,-7),(-4,4),(1,-18),(14,-17),(-6,-17),(7,-17),draw=13,nocked=True),
 pose('release',60,(-1,-17),(-1,-7),(-4,4),(-3,-17),(14,-17),(-7,-15),(7,-17),draw=0,nocked=False),
 pose('recoil',85,(0,-17),(0,-7),(-4,4),(-3,-15),(13,-16),(-5,-12),(7,-16),draw=0,nocked=False),
 pose('lower',140,(0,-17),(0,-7),(-4,4),(0,-11),(11,-14),(-3,-12),(6,-15),draw=0,nocked=False),
]
B.append(deepcopy(B[0]))
POSES={'mage':M,'shield':S,'bow':B}
EVENTS={'mage':{'cast':'spell_release'},'shield':{'block':'block_contact','bash':'bash_contact'},'bow':{'release':'projectile_release'}}
CLIPS={'mage':'cast','shield':'guard_bash','bow':'shoot'}

def head(kind,t):
    c=C();x,y=t
    def pp(points,col,edge=None):poly(c,[A(t,*p) for p in points],col,edge)
    def rr(a,b,col):rect(c,A(t,*a),A(t,*b),col)
    def dd(a,col):dot(c,A(t,*a),col)
    # Native cluster head/hat shapes, independent from limb interpolation.
    if kind=='mage':
        pp([(-6,-8),(-5,-12),(-1,-15),(2,-14),(4,-9),(8,-7),(7,-5),(-7,-5),(-9,-6)],'purple1','ink')
        pp([(-5,-9),(-4,-12),(-1,-14),(0,-11),(-2,-8)],'purple2')
        pp([(-6,-6),(6,-6),(5,-5),(-6,-5)],'gold1')
        pp([(-4,-4),(4,-4),(5,-2),(4,1),(0,2),(-4,0)],'skin1','ink')
        rr((-4,-4),(-2,0),'purple0');rr((3,-3),(4,-3),'skin2');dd((3,-2),'ink');dd((5,-1),'skin2')
        pp([(-1,0),(4,0),(2,4),(0,2)],'steel3','ink');dd((1,1),'steel2')
    elif kind=='bow':
        pp([(-6,-8),(-3,-12),(2,-12),(6,-8),(6,-5),(4,-4),(2,0),(-4,1),(-7,-3)],'green1','ink')
        pp([(-5,-8),(-2,-11),(1,-11),(4,-8),(0,-8),(-3,-5)],'green2')
        pp([(-1,-7),(4,-7),(5,-5),(6,-4),(4,-1),(0,0),(-2,-2)],'skin1','ink')
        rr((-2,-7),(-1,-4),'hair');dd((3,-5),'ink');dd((5,-4),'skin2')
        pp([(-5,-1),(1,-1),(4,1),(1,3),(-5,2)],'red1','ink');rr((-3,0),(0,0),'red2')
    else:
        pp([(-6,-9),(-3,-12),(2,-12),(6,-8),(7,-4),(5,0),(-4,1),(-7,-3)],'steel1','ink')
        pp([(-5,-8),(-2,-11),(2,-11),(4,-9),(-1,-8),(-3,-5)],'steel2')
        pp([(1,-7),(6,-6),(6,-3),(3,-2),(0,-3)],'ink');rr((3,-5),(5,-5),'gem1')
        pp([(-4,-2),(0,-1),(3,-1),(2,1),(-4,1)],'steel0');dd((-4,-8),'gold1')
    return c.image

def legs(kind,p):
    c=C();hx,hy=p['hip'];rear,front=p['feet'];col='purple0' if kind=='mage' else 'green0' if kind=='bow' else 'steel0'
    for i,fx in enumerate((rear,front)):
        a=(hx+(-2 if i==0 else 2),hy);k=(round((a[0]+fx)/2)+int(i),-4)
        poly(c,[A(a,-2,-1),A(a,2,-1),A(k,2,-1),(fx+2,-2),(fx-2,-2),A(k,-2,0)],col if i==0 else ('purple1' if kind=='mage' else 'green1' if kind=='bow' else 'steel1'),'ink')
        poly(c,[(fx-2,-4),(fx+1,-4),(fx+2,-2),(fx+4,-1),(fx+4,0),(fx-3,0),(fx-3,-2)],'brown1','ink')
        line(c,[(fx-1,-3),(fx+1,-3)],'brown2')
    return c.image

def torso(kind,p):
    c=C();t=p['top'];h=p['hip'];x,y=t;u,v=h
    if kind=='mage':
        poly(c,[(x-4,y-1),(x+3,y-1),(x+5,y+4),(u+4,v),(u+6,-3),(u+2,-2),(u-7,-3),(u-5,v),(x-5,y+5)],'purple1','ink')
        poly(c,[(x-3,y),(x,y+1),(u-1,v),(u-3,-4),(u-5,-4),(u-3,v)],'purple2')
        poly(c,[(u+2,v),(u+3,-4),(u+5,-3),(u+1,-3)],'purple0')
        line(c,[(x+1,y+2),(u+2,v),(u+3,-4)],'gold1');line(c,[(u-4,v),(u+3,v)],'gold0');dot(c,(u,v),'gold2')
    elif kind=='bow':
        poly(c,[(x-5,y-1),(x+3,y-1),(x+5,y+3),(u+3,v+2),(u-4,v+1),(x-5,y+5)],'green1','ink')
        poly(c,[(x-3,y),(x+1,y+1),(u+1,v-2),(u-3,v-2)],'green2')
        line(c,[(x-3,y),(u+2,v)],'brown0',2);line(c,[(u-4,v),(u+3,v)],'brown2',2);dot(c,(u,v),'gold1')
    else:
        poly(c,[(x-6,y-1),(x+4,y-1),(x+6,y+3),(u+5,v),(u+3,v+2),(u-5,v+2),(x-6,y+5)],'steel0','ink')
        poly(c,[(x-4,y),(x+3,y),(x+4,y+3),(u+3,v-2),(u-3,v-2),(x-4,y+4)],'steel1')
        line(c,[(x-3,y+1),(x+2,y+1),(x+3,y+2)],'steel2');line(c,[(u-4,v),(u+4,v)],'gold1',2);dot(c,(u,v),'gold2')
        poly(c,[(u-4,v+1),(u+4,v+1),(u+4,v+4),(u-3,v+4)],'red1','ink')
    return c.image

def back_detail(kind,p):
    c=C();x,y=p['top'];u,v=p['hip']
    if kind=='bow':
        # Quiver stays on back, not on the face. Short visible fletchings.
        poly(c,[(x-6,y-6),(x-3,y-7),(x-1,y+5),(x-5,y+7)],'brown1','ink')
        for j in (-6,-4):
            line(c,[(x+j,y-6),(x+j-2,y-12)],'brown2');dot(c,(x+j-2,y-12),'steel3')
    else:
        col='purple0' if kind=='mage' else 'red0';hi='purple1' if kind=='mage' else 'red1'
        poly(c,[(x-4,y),(x-6,y+1),(u-9,-4),(u-7,-2),(u-2,-3),(u-3,v)],col,'ink')
        line(c,[(x-5,y+2),(u-7,-4)],hi)
    return c.image

def limb(kind,s,e,g,far=False,open=False):
    """Tapered arm, one continuous outlined sleeve; hand separate from cuff."""
    c=C();h=C();base={'mage':'purple1','bow':'green1','shield':'steel1'}[kind];low={'mage':'purple0','bow':'green0','shield':'steel0'}[kind];hi={'mage':'purple2','bow':'green2','shield':'steel2'}[kind]
    if far:base,hi=low,base
    def quad(a,b,r1,r2):
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy) or 1;n=(-dy/length,dx/length)
        return [(round(q[0]+n[0]*r),round(q[1]+n[1]*r)) for q,r in [(a,-r1),(b,-r2),(b,r2),(a,r1)]]
    # wrist is near hand center, one step back toward elbow, not at weapon tip.
    dx,dy=e[0]-g[0],e[1]-g[1];l=math.hypot(dx,dy) or 1;w=(round(g[0]+dx/l),round(g[1]+dy/l))
    poly(c,quad(s,e,1.8,1.4),base);poly(c,quad(e,w,1.4,1.0),base)
    c.outline('ink',1,'cross')
    # Paint small highlight clusters only on the sleeve, not over the ink.
    for q in (s,A(s,1,0),(round((s[0]+e[0])/2),round((s[1]+e[1])/2)),e):
        at=P(q)
        if c.image.getpixel(at)==rgba(PAL[base]):dot(c,q,hi)
    # Explicit cuff and compact palm. Open hand extends 2 pixels, not a ball.
    x,y=g
    if open:
        poly(h,[(x-2,y-1),(x,y-2),(x+2,y-2),(x+3,y-1),(x+1,y),(x+2,y+1),(x+1,y+2),(x-2,y+1)],'skin1','ink');dot(h,(x,y-1),'skin2');dot(h,(x+1,y),'skin0')
    else:
        col='brown2' if kind=='shield' else 'skin1';highlight='gold1' if kind=='shield' else 'skin2'
        poly(h,[(x-1,y-2),(x+1,y-2),(x+2,y-1),(x+2,y+1),(x+1,y+2),(x-1,y+2),(x-2,y+1),(x-2,y-1)],col,'ink');dot(h,(x,y-1),highlight);dot(h,(x+1,y),'brown1' if kind=='shield' else 'skin0')
    return c.image,h.image,w

def staff(g):
    c=C();x,y=g
    line(c,[(x,y+12),(x,y-15)],'ink',4);line(c,[(x,y+11),(x,y-14)],'brown1',2);line(c,[(x-1,y+10),(x-1,y-12)],'brown2')
    rect(c,(x-2,y-12),(x+2,y-10),'gold1','ink')
    poly(c,[(x,y-21),(x+4,y-17),(x+3,y-13),(x,y-11),(x-4,y-15),(x-3,y-18)],'gem0','ink')
    poly(c,[(x,y-20),(x+2,y-17),(x,y-14),(x-2,y-17)],'gem1');line(c,[(x,y-19),(x-1,y-17)],'gem2')
    return c.image

def shield(g):
    c=C();x,y=g
    # Slightly angled kite shield; center grip is on the hidden back face.
    pts=[(x-4,y-8),(x+1,y-10),(x+6,y-8),(x+9,y-5),(x+8,y+4),(x+5,y+8),(x+1,y+11),(x-4,y+6),(x-6,y+1),(x-6,y-5)]
    poly(c,pts,'gold0','ink');poly(c,[(x-3,y-7),(x+1,y-8),(x+6,y-6),(x+7,y-3),(x+6,y+3),(x+1,y+9),(x-3,y+5),(x-5,y),(x-5,y-4)],'steel0')
    poly(c,[(x-3,y-6),(x+1,y-7),(x+4,y-6),(x+3,y+4),(x+1,y+7),(x-3,y+3),(x-4,y-2)],'steel1')
    line(c,[(x-3,y-8),(x+1,y-9),(x+5,y-7)],'gold1');line(c,[(x-5,y-5),(x-5,y),(x-2,y+6)],'gold1')
    poly(c,[(x+1,y-5),(x+4,y-1),(x+2,y+4),(x-1,y)],'gold1','ink');dot(c,(x+1,y-1),'gold2')
    return c.image

def shield_grip(g):
    c=C();x,y=g
    # Behind the face: a short grip joining two fastening brackets.
    rect(c,(x-2,y-4),(x+2,y+4),'brown0','ink')
    line(c,[(x,y-3),(x,y+3)],'brown2',2)
    line(c,[(x-1,y-3),(x+1,y-3)],'gold1');line(c,[(x-1,y+3),(x+1,y+3)],'gold1')
    return c.image

def arrow_at(n):
    a=C();tip=(n[0]+19,n[1]);line(a,[n,tip],'brown2')
    poly(a,[(tip[0]-3,tip[1]-1),tip,(tip[0]-3,tip[1]+1)],'steel3','ink')
    dot(a,(tip[0]-2,tip[1]),'steel3');line(a,[n,A(n,2,-1)],'steel3');line(a,[n,A(n,2,1)],'steel3')
    return a.image

def bow(g,draw,nocked):
    c=C();string=C();x,y=g
    bend=round(draw/4);top=(x-6-bend,y-12+bend//2);bot=(x-6-bend,y+12-bend//2)
    n=(x-draw,y-1) if nocked else (top[0],y-1)
    line(string,[top,n,bot],'string')
    # Curved limbs sweep away from the target; the center is the forwardmost
    # point. Avoid a double-lobed B silhouette. Only tip positions flex.
    path=[top,(x-3-bend//2,y-9),(x-1,y-5),(x,y),(x-1,y+5),(x-3-bend//2,y+9),bot]
    line(c,path,'ink',3);line(c,path,'brown2',1);line(c,[path[1],path[2]],'gold1');line(c,[path[4],path[5]],'brown1');line(c,[(x,y-2),(x,y+2)],'brown0',2)
    return c.image,string.image,arrow_at(n) if nocked else blank(),{'bow_top':top,'bow_bottom':bot,'nock':n}

def effects(kind,p,index,release_pose=None):
    c=C();phase=p['phase'];x,y=p['near']
    if kind=='mage':
        if phase in ('charge','aim'):
            r=2 if phase=='charge' else 3
            poly(c,[(x+4,y-r),(x+4+r,y),(x+4,y+r),(x+4-r,y)],'gem1');dot(c,(x+4,y),'gem2');dot(c,(x+7,y-3),'gem1')
        elif phase in ('cast','follow','settle'):
            rx,cy=(release_pose or p)['near'];cx=rx+({'cast':7,'follow':16,'settle':26}[phase])
            poly(c,[(cx-4,cy),(cx,cy-3),(cx+4,cy),(cx,cy+3)],'gem0');line(c,[(cx-2,cy),(cx+3,cy)],'gem1',3);dot(c,(cx+2,cy-1),'gem2');dot(c,(cx-6,cy+2),'gem1')
    elif kind=='shield' and phase in ('block','bash'):
        cx=x+10;cy=y-2
        for dx,dy in ((0,-5),(4,-3),(5,1),(3,5)):
            line(c,[(cx+dx,cy+dy),(cx+dx+2,cy+dy)],'gold1');dot(c,(cx+dx,cy+dy),'gold2')
    elif kind=='bow' and phase in ('release','recoil'):
        x,y=(release_pose or p)['far'];return arrow_at((x-5+(0 if phase=='release' else 14),y-1))
    return c.image

def render(kind,p):
    t=p['top'];near=p['near'];far=p['far'];s=A(t,0,1);fs=A(t,2,1) if kind=='bow' else A(t,-3,1)
    na,nh,nw=limb(kind,s,p['ne'],near,open=bool(p.get('open')));fa,fh,fw=limb(kind,fs,p['fe'],far,far=True)
    layers=[('back',back_detail(kind,p)),('legs',legs(kind,p)),('far_arm',fa),('torso',torso(kind,p)),('head',head(kind,t)),('near_arm',na)]
    if kind=='mage':
        # Staff on far side, held through every pose. Hand covers its handle.
        layers.extend([('attachment',blank()),('equipment',staff(far)),('far_hand',fh),('near_hand',nh),('arrow',blank())]);extra={}
    elif kind=='shield':
        # The shield face deliberately occludes the hand on its back.
        layers.extend([('far_hand',fh),('attachment',shield_grip(near)),('near_hand',nh),('equipment',shield(near)),('arrow',blank())]);extra={}
    else:
        eq,string,arrow,extra=bow(far,p['draw'],p['nocked']);layers.extend([('attachment',string),('equipment',eq),('arrow',arrow),('far_hand',fh),('near_hand',nh)])
    meta={k:list(P(v)) for k,v in {'near_hand':near,'far_hand':far,'near_wrist':nw,'far_wrist':fw,'near_elbow':p['ne'],'far_elbow':p['fe'],'near_shoulder':s,'far_shoulder':fs,**extra}.items()}
    # Event sockets refer to actual visible emission points. Runtime projectile
    # uses metadata; FX frames are optional demo layers, not hitboxes.
    if kind=='mage':meta['spell_origin']=list(P(A(near,3,0)))
    if kind=='shield':meta['shield_face']=list(P(A(near,9,0)))
    if kind=='bow':meta['projectile_origin']=list(P(A(far,-5,-1)))
    return comp(layers),layers,meta

def points(im):return {(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))[3]}
def check_frame(kind,p,frame):
    im,ls,m=frame;d=dict(ls);b=im.getbbox()
    if not b or min(b[0],b[1],SIZE[0]-b[2],SIZE[1]-b[3])<1:raise ValueError('Clipped body/equipment')
    if b[3]>ANCHOR[1]+1:raise ValueError('Equipment or actor penetrates floor')
    if set(im.getchannel('A').tobytes())!={0,255}:raise ValueError('Nonbinary alpha')
    for hand in ('near','far'):
        h=points(d[hand+'_hand']);a=points(d[hand+'_arm']);w=tuple(m[hand+'_wrist']);g=tuple(m[hand+'_hand']);e=m[hand+'_elbow'];s=m[hand+'_shoulder']
        if w not in h or w not in a or g not in h:raise ValueError(f'{hand} wrist or hand detached')
        if not 2<=math.dist(s,e)<=9 or not 1<=math.dist(e,w)<=9:raise ValueError(f'{hand} arm outside authored projection range: {p["phase"]}')
    eq=points(d['equipment']);hand='near' if kind=='shield' else 'far';g=tuple(m[hand+'_hand'])
    if g not in eq or len(eq & points(d[hand+'_hand']))<2:raise ValueError('Equipment grip detached')
    if kind=='shield' and (g not in points(d['attachment']) or len(points(d['attachment'])&points(d['near_hand']))<2):raise ValueError('Shield rear grip detached')
    if kind=='bow' and any(tuple(m[k]) not in points(d['attachment']) or tuple(m[k]) not in eq for k in ('bow_top','bow_bottom')):raise ValueError('Bow string end disconnected')
    if kind=='bow' and p['nocked']:
        n=tuple(m['nock'])
        if n!=tuple(m['near_hand']) or n not in points(d['arrow']) or n not in points(d['attachment']):raise ValueError('Draw hand, arrow nock and string do not meet')
    if kind=='bow' and not p['nocked'] and d['arrow'].getbbox():raise ValueError('Arrow still attached after release')
    if comp(ls).tobytes()!=im.tobytes():raise ValueError('Layer mismatch')
    return {'phase':p['phase'],'grip_contact':True,'padding':min(b[0],b[1],SIZE[0]-b[2],SIZE[1]-b[3])}

def validate(kind,ps,frames):
    if len(ps)!=len(frames) or not ps:raise ValueError('Frame count mismatch')
    if ps[0]!=ps[-1] or ps[0]['phase']!='ready':raise ValueError('Return to ready missing')
    if any(type(p['ms'])!=int or p['ms']<10 or p['ms']>3000 for p in ps):raise ValueError('Invalid frame timing')
    phases=[p['phase'] for p in ps]
    if any(phases.count(name)!=1 for name in EVENTS[kind]):raise ValueError('Missing/duplicated event pose')
    if kind=='bow':
        a,r=phases.index('aim'),phases.index('release')
        if not a<r or ps[a]['draw']<10 or not ps[a]['nocked'] or any(p['nocked'] or p['draw'] for p in ps[r:]):raise ValueError('Bow release timeline invalid')
        draws=[p['draw'] for p in ps[:r]]
        if draws!=sorted(draws):raise ValueError('Draw distance regresses before release')
    elif kind=='mage':
        a,r,f=map(phases.index,('charge','cast','follow'))
        if not a<r<f or ps[r]['near'][0]-ps[a]['near'][0]<4 or ps[f]['near'][1]-ps[r]['near'][1]<3:raise ValueError('Casting arm not extending and lowering')
    else:
        g,b,h,l=map(phases.index,('guard','block','bash','lower'))
        if not g<b<h<l or ps[0]['near'][1]-ps[g]['near'][1]<5 or ps[h]['near'][0]-ps[b]['near'][0]<5 or ps[l]['near'][1]-ps[g]['near'][1]<5:raise ValueError('Shield raise, push or lower missing')
    return [check_frame(kind,p,f) for p,f in zip(ps,frames)]

def preview(im,scale=4):
    bg=Image.new('RGBA',SIZE,'#737f7e');d=ImageDraw.Draw(bg);d.rectangle((0,ANCHOR[1]+1,SIZE[0],SIZE[1]),fill='#414e4d');d.line((0,ANCHOR[1]+1,SIZE[0],ANCHOR[1]+1),fill='#a3a898');bg.alpha_composite(im)
    return bg.crop((8,5,76,53)).resize((68*scale,48*scale),Image.Resampling.NEAREST).convert('RGB')

def gif(ims,ps,out):
    a=[preview(im,5) for im in ims];a[0].save(out,save_all=True,append_images=a[1:],duration=[p['ms'] for p in ps],loop=0,disposal=2,optimize=False)

def export(kind,out,ps=None):
    ps=deepcopy(POSES[kind] if ps is None else ps);out=Path(out);frames=[render(kind,p) for p in ps];checks=validate(kind,ps,frames);out.mkdir(parents=True,exist_ok=True)
    ims=[f[0] for f in frames];dur=[p['ms'] for p in ps];release=next((p for p in ps if p['phase'] in ('cast','release')),None);fx=[effects(kind,p,i,release) for i,p in enumerate(ps)];withfx=[Image.alpha_composite(i,e) for i,e in zip(ims,fx)]
    clip=CLIPS[kind];ims[0].save(out/'entity.png');eq=dict(frames[0][1])['equipment']
    if kind=='bow':eq=comp([('attachment',dict(frames[0][1])['attachment']),('equipment',eq)])
    q=eq.crop(eq.getbbox());n=40 if kind=='mage' else 32;icon=Image.new('RGBA',(n,n));icon.alpha_composite(q,((n-q.width)//2,(n-q.height)//2));icon.save(out/'equipment-icon.png')
    (out/'poses.json').write_text(json.dumps(ps,indent=2)+'\n')
    meta=write_sheet(ims,out/'action-east.png',dur,anchor=ANCHOR,loop=False,clip_id=clip,direction='east',sockets=[f[2] for f in frames]);meta['phases']=[p['phase'] for p in ps];meta['events']=[{'frame':i,'type':EVENTS[kind][p['phase']]} for i,p in enumerate(ps) if p['phase'] in EVENTS[kind]]
    meta['layer_order']=[]
    for k,_ in frames[0][1]:
        sh=Image.new('RGBA',(SIZE[0]*len(ps),SIZE[1]));name='layer-'+k+'.png'
        for i,f in enumerate(frames):sh.paste(dict(f[1])[k],(i*SIZE[0],0))
        sh.save(out/name);meta['layer_order'].append({'id':k,'file':name})
    sh=Image.new('RGBA',(SIZE[0]*len(ps),SIZE[1]))
    for i,im in enumerate(fx):sh.paste(im,(i*SIZE[0],0))
    sh.save(out/'optional-fx.png');meta['optional_fx']='optional-fx.png';(out/'action-east.json').write_text(json.dumps(meta,indent=2)+'\n')
    manifest={'schema_version':1,'alpha_policy':'binary','palette':list(PAL.values()),'assets':[{'id':kind+'-study','kind':'character','file':'entity.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':'poses.json','clips':['action-east.json'],'required_clips':[{'id':clip,'direction':'east'}]},{'id':kind+'-equipment','kind':'equipment','file':'equipment-icon.png','size':[n,n],'anchor_px':[n//2,n//2],'source':'poses.json','clips':[]}]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');a=audit(out/'manifest.json');(out/'audit.json').write_text(json.dumps(a,indent=2)+'\n');assert a['status']=='PASS',a['errors']
    gif(ims,ps,out/'no-fx.gif');gif(withfx,ps,out/'with-fx.gif')
    (out/'checks.json').write_text(json.dumps({'status':'PASS','scope':'local mechanical heuristics; not visual or gameplay approval','frames':checks},indent=2)+'\n')
    # Complete filmstrip, equal crop/scale. No effects to hide anatomy.
    cw,ch=204,168;b=Image.new('RGB',(cw*3,ch*3+24),'#202a31');d=ImageDraw.Draw(b);d.text((8,7),kind.upper()+' / NATIVE PIXELS / NO FX',fill='white')
    for i,(p,im) in enumerate(zip(ps,ims)):
        x=i%3*cw;y=24+i//3*ch;d.text((x+5,y+4),f'{i+1:02} {p["phase"]} / {p["ms"]}ms',fill='white');b.paste(preview(im,3),(x,y+22))
    b.save(out/'filmstrip.png')
    return frames

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--kind',choices=POSES);p.add_argument('--poses',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.poses and not a.kind:p.error('--poses requires --kind')
    if a.kind:export(a.kind,a.out,json.loads(a.poses.read_text()) if a.poses else None)
    else:
        for k in POSES:export(k,a.out/k)
if __name__=='__main__':main()
