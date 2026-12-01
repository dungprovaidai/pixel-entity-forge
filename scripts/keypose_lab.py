#!/usr/bin/env python3
"""Original native-pixel side-profile attack study. Authored poses, CPU-only.
Not an automatic anatomy generator. East-only authored benchmark.
"""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw
from pixelkit import PixelCanvas,write_sheet,write_gif,pixel_preview
from grip_rig import offset
from combat_rig import composite
SIZE=(80,72); ANCHOR=(36,48)
PAL={'ink':'#24212b','shade':'#353747','steel0':'#424858','steel1':'#667b8b','steel2':'#9fbbc3','steel3':'#d5e4df','edge':'#f5f4de','cloth0':'#422e3e','cloth1':'#78404e','cloth2':'#ac5a54','leather0':'#49313a','leather1':'#80534a','leather2':'#b07b59','gold0':'#9a603e','gold1':'#e0b56c','gold2':'#f5dd96','eye':'#83d2c3'}
# top (shoulder line), hip, rear knee/boot, front knee/boot,
# main elbow and grip, blade angle, far elbow/hand, cape swing, head shift.
# Keyed separately by weapon; positive x faces east, y down.
# The shoulder positions follow the drawn chest, not a free-floating pivot.
def K(phase,ms,top,hip,rk,rf,fk,ff,elbow,grip,angle,other_elbow,other_hand,cape,head=(0,0)):
    return dict(phase=phase,ms=ms,top=top,hip=hip,rear_knee=rk,rear_foot=rf,front_knee=fk,front_foot=ff,elbow=elbow,grip=grip,angle=angle,other_elbow=other_elbow,other_hand=other_hand,cape=cape,head=head)
SWORD=[
 K('ready',130,(-1,-16),(-1,-8),(-4,-5),(-5,0),(3,-5),(4,0),(3,-12),(8,-12),-35,(-6,-12),(-7,-8),0),
 K('load',100,(-3,-14),(-2,-7),(-5,-4),(-6,0),(4,-4),(5,0),(0,-10),(4,-13),-75,(-7,-11),(-6,-7),0),
 K('raise',85,(-3,-16),(-2,-8),(-5,-5),(-6,0),(3,-5),(5,0),(2,-21),(5,-24),-110,(-7,-13),(-5,-9),-1),
 K('windup',120,(-4,-16),(-2,-8),(-5,-5),(-6,0),(3,-5),(5,0),(-6,-20),(-8,-23),-150,(-6,-12),(-2,-10),-2,(1,0)),
 K('cut',35,(0,-16),(-1,-8),(-4,-5),(-6,0),(4,-5),(7,0),(4,-20),(6,-22),-65,(-4,-12),(-6,-8),-3),
 K('strike',45,(3,-15),(0,-8),(-4,-5),(-6,0),(5,-5),(9,0),(9,-16),(12,-13),-12,(-3,-13),(-5,-9),-3,(1,0)),
 K('follow',75,(5,-12),(2,-7),(-3,-5),(-6,0),(7,-4),(10,0),(10,-10),(13,-9),24,(0,-13),(-3,-10),-5,(1,1)),
 K('settle',90,(3,-13),(1,-7),(-3,-4),(-5,0),(6,-4),(9,0),(7,-9),(10,-10),28,(-1,-12),(-4,-8),-3),
 K('recover',100,(1,-15),(0,-8),(-4,-5),(-5,0),(4,-5),(6,0),(5,-11),(9,-10),15,(-4,-12),(-6,-8),-1),
 K('ready',100,(-1,-16),(-1,-8),(-4,-5),(-5,0),(3,-5),(4,0),(3,-12),(8,-12),-35,(-6,-12),(-7,-8),0)]
HEAVY=[
 K('ready',150,(-1,-16),(-1,-8),(-5,-5),(-6,0),(3,-5),(5,0),(3,-11),(8,-12),-35,(-4,-11),None,0),
 K('load',130,(-3,-13),(-2,-7),(-6,-4),(-7,0),(4,-4),(6,0),(0,-9),(5,-12),-65,(-6,-10),None,0),
 K('raise',110,(-4,-16),(-2,-8),(-6,-5),(-7,0),(4,-5),(6,0),(2,-21),(5,-24),-100,(-1,-21),None,-1),
 K('windup',180,(-4,-17),(-2,-9),(-6,-5),(-7,0),(4,-5),(6,0),(0,-22),(2,-27),-145,(1,-20),None,-3,(1,0)),
 K('cut',40,(0,-16),(-1,-8),(-5,-5),(-7,0),(5,-5),(8,0),(5,-20),(7,-22),-70,(2,-17),None,-4),
 K('strike',55,(3,-14),(0,-8),(-4,-5),(-7,0),(6,-5),(10,0),(9,-16),(13,-13),-10,(-1,-12),None,-5,(1,0)),
 K('follow',90,(5,-11),(2,-6),(-3,-4),(-7,0),(8,-4),(11,0),(10,-10),(13,-11),23,(3,-9),None,-6,(1,1)),
 K('brace',150,(3,-11),(1,-6),(-3,-4),(-6,0),(7,-4),(10,0),(7,-10),(10,-13),28,(0,-10),None,-4,(1,1)),
 K('lift',130,(1,-14),(0,-7),(-4,-4),(-6,0),(5,-4),(8,0),(5,-10),(9,-10),12,(-3,-10),None,-2),
 K('recover',120,(0,-15),(0,-8),(-5,-5),(-6,0),(4,-5),(6,0),(4,-11),(9,-12),-20,(-4,-11),None,-1),
 K('ready',130,(-1,-16),(-1,-8),(-5,-5),(-6,0),(3,-5),(5,0),(3,-11),(8,-12),-35,(-4,-11),None,0)]
POSES={'sword':SWORD,'greatsword':HEAVY}
# Head is deliberately hand-painted at native resolution. Profile: brow/visor
# point forward, back helmet rounded, light upper-left, cloth under chin.
HEAD=[
 '....III......',
 '...IGGI......',
 '..IGLLGI.....',
 '.IGLLLLGI....',
 '.IGLMMMMGI...',
 'IGLMMMMMMII..',
 'IGMMDDIIIIII.',
 'IGMDDIEETDDI.',
 '.IGDDIIIIMDI.',
 '.IGDMMLMDDI..',
 '..IGDDDDDI...',
 '...IRRRII....',
 '....IRRI.....',
 '.....II......',
]
LEGEND={'I':'ink','G':'steel0','L':'steel2','M':'steel1','D':'shade','E':'eye','T':'steel3','R':'cloth1'}

def P(xy):return (ANCHOR[0]+xy[0],ANCHOR[1]+xy[1])
def A(p,x,y):return(p[0]+x,p[1]+y)
def mid(p,q):return(round((p[0]+q[0])/2),round((p[1]+q[1])/2))
def canvas():return PixelCanvas(SIZE,PAL)
def blank():return Image.new('RGBA',SIZE)
def norm(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy) or 1
    return (-dy/n,dx/n)
def crosspoint(p,n,k):return(round(p[0]+n[0]*k),round(p[1]+n[1]*k))
def segment(c,a,b,ra,rb,fill,hi):
    n=norm(a,b); pts=[crosspoint(a,n,-ra),crosspoint(b,n,-rb),crosspoint(b,n,rb),crosspoint(a,n,ra)]
    c.poly(pts,fill,'ink')
    # 1px illuminated plane on upper edge, not a double outer contour
    q=mid(a,b); e=crosspoint(q,n,-max(0,ra-1)); c.line([a,e],hi)

def leg(hip,knee,foot,far=False):
    c=canvas(); base='shade' if far else 'steel0'; light='steel0' if far else 'steel1'
    ankle=A(foot,0,-2);segment(c,hip,knee,2.5,2,base,light);segment(c,knee,ankle,2,1.7,base,light)
    x,y=foot;c.poly([(x-2,y-4),(x+1,y-4),(x+2,y-2),(x+4,y-1),(x+4,y),(x-3,y),(x-3,y-2)],'leather0','ink')
    c.line([(x-2,y-3),(x+1,y-3)],'leather1');c.line([(x-1,y-1),(x+3,y-1)],'leather2' if not far else 'leather1')
    return c.image

def cape(top,hip,drag):
    c=canvas();x,y=top;h,k=hip
    c.poly([(x-4,y-1),(x-7,y+3),(h-6+drag,k+1),(h-6+drag,k+5),(h-2+drag,k+4),(h+1,k+1),(x-1,y+2)],'cloth0','ink')
    c.poly([(x-4,y),(x-5,y+3),(h-5+drag,k+3),(h-2+drag,k+2),(x-1,y+2)],'cloth1')
    c.line([(x-5,y+1),(x-5,y+3),(h-5+drag,k+1)],'cloth2')
    return c.image

def chest(top,hip):
    c=canvas();x,y=top;h,k=hip
    c.poly([(x-4,y-3),(x+2,y-3),(x+5,y-1),(x+5,y+2),(h+3,k-1),(h+4,k+1),(h-4,k+1),(h-5,k-1),(x-5,y+3),(x-6,y-1)],'steel0','ink')
    c.poly([(x-3,y-2),(x+2,y-2),(x+4,y),(x+3,y+3),(h+2,k-2),(h-3,k-2),(x-4,y+1)],'steel1')
    c.poly([(x-2,y-2),(x+2,y-2),(x+3,y),(x+1,y+1),(x-3,y)],'steel2')
    c.line([(x+4,y+1),(h+2,k-2)],'shade')
    c.line([(h-4,k-1),(h+3,k-1)],'leather0',2);c.line([(h-2,k-1),(h,k-1)],'gold1')
    c.poly([(h-4,k+1),(h+3,k+1),(h+2,k+4),(h-3,k+3)],'cloth0','ink')
    c.line([(h-3,k+1),(h+2,k+1)],'cloth1')
    return c.image

def head(top,shift):
    c=canvas();x,y=top;c.matrix(HEAD,LEGEND,(x-5+shift[0],y-11+shift[1]));return c.image

def arm(s,e,w,far=False):
    c=canvas();base='steel0' if far else 'steel1'; hi='steel1' if far else 'steel2'
    # Shape each arm segment; elbow bend remains visible, shoulder cap is small.
    segment(c,s,e,2.5,1.7,base,hi);segment(c,e,w,1.7,1.8,'shade' if far else 'steel0',hi)
    x,y=s;c.poly([(x-2,y-1),(x-1,y-3),(x+2,y-3),(x+3,y-1),(x+2,y+1),(x-1,y+1)],base,'ink')
    c.line([(x-1,y-2),(x+1,y-2)],hi)
    c.dot(*e,'steel0' if far else 'steel1')
    return c.image

def glove(g,angle,far=False):
    c=canvas();p=lambda t,k:offset(g,t,angle,k)
    # Fingers span the grip transversely. Thumb lies along the handle.
    c.poly([p(-2,0),p(-1,-2),p(1,-2),p(2,-1),p(2,1),p(0,2),p(-2,1)],'steel0','ink')
    c.line([p(-1,-1),p(1,-1)],'steel2' if far else 'steel3')
    c.dot(*g,'steel2');c.dot(*p(0,1),'steel0');return c.image

def weapon(kind,g,angle,size=SIZE):
    c=PixelCanvas(size,PAL);heavy=kind=='greatsword'; reach=23 if heavy else 17; pommel=10 if heavy else 5;guard=5 if heavy else 4;width=3 if heavy else 2
    p=lambda t,k=0:offset(g,t,angle,k)
    def poly(points,col,edge=None):c.poly([p(t,k) for t,k in points],col,edge)
    def line(points,col,w=1):c.line([p(t,k) for t,k in points],col,w)
    line([(-pommel+1,0),(guard,0)],'ink',3);line([(-pommel+1,0),(guard-1,0)],'leather1')
    for t in range(-pommel+2,guard-1,3):c.dot(*p(t),'leather2')
    poly([(-pommel,-1),(-pommel+1,-2),(-pommel+2,-1),(-pommel+2,1),(-pommel+1,2),(-pommel,1)],'gold0','ink');c.dot(*p(-pommel+1,-1),'gold1')
    poly([(guard+1,-width),(reach-4,-width),(reach,0),(reach-4,width),(guard+1,width)],'steel1','ink')
    poly([(guard+2,-width+1),(reach-4,-width+1),(reach-1,0),(guard+2,0)],'steel2')
    line([(guard+2,-width+1),(reach-4,-width+1)],'steel3');line([(guard+2,1),(reach-4,1)],'steel0')
    if heavy:line([(guard+3,0),(reach-5,0)],'eye')
    poly([(guard-1,-width),(guard,-width-1),(guard+1,-width),(guard+1,width),(guard,width+1),(guard-1,width)],'gold0','ink');line([(guard,-width),(guard,width)],'gold1')
    return c.image,dict(grip=list(g),off_grip=list(p(-5)),tip=list(p(reach)),guard=list(p(guard)),pommel=list(p(-pommel)))

def render(kind,index,poses=None):
    p=(POSES[kind] if poses is None else poses)[index];top,hip=P(p['top']),P(p['hip']);g=P(p['grip']);e=P(p['elbow']);ang=p['angle'];s=A(top,2,0);o_s=A(top,0 if kind=='greatsword' and p['phase'] in ('raise','windup') else -3,0)
    w,m=weapon(kind,g,ang)
    two=kind=='greatsword';og=tuple(m['off_grip']) if two else P(p['other_hand']);oe=P(p['other_elbow'])
    # Choose the valid projected elbow closest to the authored key pose.
    def fit_elbow(a,b,hint):
        candidates=[]
        for x in range(a[0]-7,a[0]+8):
            for y in range(a[1]-7,a[1]+8):
                q=(x,y);d1=math.dist(a,q);d2=math.dist(q,b)
                if 3.5<=d1<=6.5 and 3.5<=d2<=6.5:
                    candidates.append((math.dist(q,hint)**2+.5*((d1-5)**2+(d2-5)**2),q))
        if not candidates:raise ValueError(f'Unreachable {a} -> {b}')
        return min(candidates)[1]
    e=fit_elbow(s,g,e);oe=fit_elbow(o_s,og,oe)
    far=arm(o_s,oe,og,True);near=arm(s,e,g)
    far_leg=leg(A(hip,-2,0),P(p['rear_knee']),P(p['rear_foot']),True)
    near_leg=leg(A(hip,2,0),P(p['front_knee']),P(p['front_foot']))
    # During rear windup the blade belongs behind the head. Both arms still
    # follow the contact; expose fist at the top edge rather than paste over visor.
    layers=[('cape',cape(top,hip,p['cape'])),('rear-leg',far_leg)]
    if not two: layers += [('far-arm',far),('far-glove',glove(og,90,True))]
    layers += [('front-leg',near_leg),('chest',chest(top,hip))]
    if two: layers += [('far-arm',far)]
    if p['phase']=='windup':layers += [('weapon',w),('head',head(top,p['head']))]
    else:layers += [('head',head(top,p['head'])),('weapon',w)]
    layers += [('near-arm',near)]
    if two: layers += [('far-glove',glove(og,ang,True))]
    layers += [('near-glove',glove(g,ang))]
    # The one-handed free arm belongs behind the chest; both heavy gloves overlay the handle.
    im=composite([v for _,v in layers],SIZE);m.update(shoulder=list(s),elbow=list(e),off_shoulder=list(o_s),off_elbow=list(oe),off_hand=list(og),phase=p['phase'],hands=2 if two else 1,foot_anchor=list(ANCHOR),rear_foot=list(P(p['rear_foot'])),front_foot=list(P(p['front_foot'])))
    return im,layers,m

def validate_poses(kind,ps):
    if not isinstance(ps,list) or not 6<=len(ps)<=64:raise ValueError('Pose list must contain 6..64 entries')
    keys=set(POSES[kind][0]);required=('top','hip','rear_knee','rear_foot','front_knee','front_foot','elbow','grip','other_elbow','head')
    for pose in ps:
        if not isinstance(pose,dict) or set(pose)!=keys:raise ValueError('Pose fields must match the bundled poses.json schema')
        for key in required+(() if kind=='greatsword' else ('other_hand',)):
            v=pose[key]
            if not isinstance(v,(tuple,list)) or len(v)!=2 or any(type(i)!=int or not -48<=i<=48 for i in v):raise ValueError(f'Invalid point {key}: {v}')
        if kind=='greatsword' and pose['other_hand'] is not None:raise ValueError('Two-handed off-grip is derived from the shared handle')
        if pose['front_foot'][1]!=0 or pose['rear_foot'][1]!=0:raise ValueError('This grounded side-profile template requires both feet on the floor; author aerial actions separately')
        if type(pose['ms'])!=int or not 10<=pose['ms']<=3000:raise ValueError('Invalid duration')
        if type(pose['angle'])!=int or not -360<=pose['angle']<=360 or type(pose['cape'])!=int or abs(pose['cape'])>16:raise ValueError('Invalid angle or cape offset')
        if not isinstance(pose['phase'],str):raise ValueError('Invalid phase')
    phases=[p['phase'] for p in ps]
    if phases[0]!='ready' or phases[-1]!='ready' or any(phases.count(k)!=1 for k in ('load','windup','strike','follow')):raise ValueError('Missing or ambiguous required phases')
    if not phases.index('load')<phases.index('windup')<phases.index('strike')<phases.index('follow'):raise ValueError('Invalid phase order')
    if any(ps[0][k]!=ps[-1][k] for k in keys-{'ms'}):raise ValueError('Return pose must match ready')

def check_frame(kind,frame):
    """Fail on actual rendered grip/guard, projected anatomy and floor errors.
    These are mechanical constraints, not a visual beauty score.
    """
    im,layers,m=frame;ld=dict(layers);w=ld['weapon'];box=im.getbbox()
    if not box or min(box[0],box[1],SIZE[0]-box[2],SIZE[1]-box[3])<1:raise ValueError('Frame has insufficient padding')
    if w.getbbox()[3]>ANCHOR[1]+1:raise ValueError('Weapon crosses the ground plane in grounded profile animation')
    for a,b in [('shoulder','elbow'),('elbow','grip'),('off_shoulder','off_elbow'),('off_elbow','off_hand')]:
        if not 3.5<=math.dist(m[a],m[b])<=6.5:raise ValueError(f'Projected limb length invalid: {a}, {b}')
    pairs=[('near-glove','near-arm','grip')]+([('far-glove','far-arm','off_hand')] if kind=='greatsword' else [])
    for glove,limb,key in pairs:
        xy=tuple(m[key]);hand=ld[glove];guard=tuple(m['guard'])
        if not (w.getpixel(xy)[3] and ld[limb].getpixel(xy)[3] and hand.getpixel(xy)[3]):raise ValueError('Broken hand/handle/arm contact')
        if hand.getpixel(guard)[3] or im.getpixel(xy)!=hand.getpixel(xy):raise ValueError('Grip hidden or glove overlaps guard')
    if kind=='greatsword' and (m['off_grip']!=m['off_hand'] or ld['near-glove'].getpixel(tuple(m['off_hand']))[3]):raise ValueError('Two-hand grip invalid')
    expected=23 if kind=='greatsword' else 17
    if abs(math.dist(m['grip'],m['tip'])-expected)>.8:raise ValueError('Weapon reach changed')
    if set(im.getchannel('A').getdata())!={0,255}:raise ValueError('Expected binary alpha with transparent padding')
    return {'phase':m['phase'],'grip_reach_px':round(math.dist(m['grip'],m['tip']),3),'weapon_bottom_px':w.getbbox()[3]-1,'padding_px':min(box[0],box[1],SIZE[0]-box[2],SIZE[1]-box[3]),'hands':len(pairs)}

def export(kind,out,poses=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);ps=POSES[kind] if poses is None else poses;validate_poses(kind,ps);frames=[render(kind,i,ps) for i in range(len(ps))];ims=[r[0] for r in frames];ds=[p['ms'] for p in ps]
    report=[check_frame(kind,r) for r in frames]
    (out/'mechanical-report.json').write_text(json.dumps({'status':'PASS','scope':'grounded profile mechanical checks only','frames':report},indent=2)+'\n')
    (out/'poses.json').write_text(json.dumps(ps,indent=2)+'\n');ims[0].save(out/'entity.png');weapon(kind,(17,30),-45,(48,48))[0].save(out/'weapon-icon.png')
    sheet=out/'attack-east.png';meta=write_sheet(ims,sheet,ds,anchor=ANCHOR,clip_id='attack',direction='east',loop=False,sockets=[{k:v for k,v in r[2].items() if isinstance(v,list) and len(v)==2} for r in frames]);meta.update(phases=[p['phase'] for p in ps],events=[{'frame':next(i for i,p in enumerate(ps) if p['phase']=='strike'),'type':'impact_window_start'},{'frame':next(i for i,p in enumerate(ps) if p['phase']=='follow'),'type':'impact_window_end'}],layer_order_by_frame=[[k for k,_ in r[1]] for r in frames],layer_files={k:f'attack-east.layer-{k}.png' for k,_ in frames[0][1]})
    for k,name in meta['layer_files'].items():
        s=Image.new('RGBA',(SIZE[0]*len(frames),SIZE[1]))
        for i,r in enumerate(frames):s.paste(dict(r[1])[k],(SIZE[0]*i,0))
        s.save(out/name)
    (out/'attack-east.json').write_text(json.dumps(meta,indent=2)+'\n');write_gif(ims,out/'attack-east.gif',ds,scale=5,background='#454b50')
    manifest={'schema_version':1,'alpha_policy':'binary','palette':list(PAL.values()),'assets':[{'id':kind+'-keypose','kind':'character','file':'entity.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':'poses.json','clips':['attack-east.json'],'required_clips':[{'id':'attack','direction':'east'}]}]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return frames

def board(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);allf={k:export(k,out/k) for k in POSES}
    for kind,frames in allf.items():
        fs=[r[0] for r in frames];b=Image.new('RGB',(len(fs)*240,242),'#222932');d=ImageDraw.Draw(b)
        for i,im in enumerate(fs):
            b.paste(pixel_preview(im,3,'#454b50'),(240*i,18));d.text((240*i+4,3),f'{i+1} {POSES[kind][i]["phase"]}',fill='white')
        b.save(out/f'{kind}-filmstrip.png')
        # Anatomy review: remove weapon, but keep fists in pose. A separate
        # silhouette row exposes whether the body actually changes posture.
        b=Image.new('RGB',(len(fs)*240,2*234),'#222932');d=ImageDraw.Draw(b)
        for i,r in enumerate(frames):
            a=composite([v for k,v in r[1] if k!='weapon'],SIZE);sil=Image.new('RGBA',SIZE,'#101216');sil.putalpha(a.getchannel('A'))
            b.paste(pixel_preview(a,3,'#626a69'),(240*i,12));b.paste(pixel_preview(sil,3,'#b1b4ad'),(240*i,246));d.text((240*i+4,1),POSES[kind][i]['phase'],fill='white')
        b.save(out/f'{kind}-body-review.png')
    return allf
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',required=True,type=Path);a.add_argument('--weapon',choices=list(POSES));a.add_argument('--poses',type=Path,help='Edited pose JSON; requires --weapon');args=a.parse_args()
    if args.poses and not args.weapon:a.error('--poses requires --weapon')
    export(args.weapon,args.out,json.loads(args.poses.read_text()) if args.poses else None) if args.weapon else board(args.out)
