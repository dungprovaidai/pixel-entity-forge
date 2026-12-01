#!/usr/bin/env python3
"""Native-grid grip studies. Preserve v3.2 body scale; author separate fist stamps.
Profile-facing sword/greatsword only. No generated imagery or external runtime.
"""
import argparse,json,math
from copy import deepcopy
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import keypose_lab as old
from pixelkit import PixelCanvas, pixel_preview, rgba, write_sheet, write_gif
from combat_rig import composite
from audit import audit
SIZE,ANCHOR=old.SIZE,old.ANCHOR
PAL={**old.PAL,'glove0':'#44353a','glove1':'#88624d','glove2':'#bd9069','glove3':'#dcb18a','far0':'#3c353e','far1':'#6e5046','far2':'#a17959'}
# East and northeast thumb-first silhouettes. Each is hand-authored. The
# central cell (2,2) is the shaft center; thumb is on the blade-facing side.
# Quarter-turns are exact grid permutations, not resampled image rotation.
STAMP_E=( '.III.', 'IGGHI', 'ILMMI', 'IDLLI', '.III.' )
STAMP_NE=('..II.', '.IGHI', 'IGMMI', 'IDMI.', '.II..')
STAMP_FREE=('.III.', 'IGGII', 'ILMMI', 'IDLLI', '.III.')
# Small authored corrections to keep the off hand away from the visor.
POSES=deepcopy(old.POSES)
POSES['greatsword'][6].update(grip=(17,-12),head=(0,1))
POSES['greatsword'][7].update(grip=(12,-13))
# Preserve exact v3.3 poses for regressions. The default is now an authored
# low finish: elbows follow the downward stroke, then hands lift only after
# a low hold. Keep original actor scale and weapon geometry.
LEGACY_POSES=deepcopy(POSES)
POSES['sword'][6].update(grip=(12,-6),angle=14,elbow=(7,-7),other_elbow=(-1,-9),other_hand=(-4,-7))
POSES['sword'][7].update(grip=(10,-6),angle=12,elbow=(5,-8),other_elbow=(-2,-9),other_hand=(-4,-7))
POSES['sword'][8].update(grip=(9,-9),angle=-5,elbow=(4,-10))
POSES['greatsword'][6].update(grip=(14,-6),angle=10,elbow=(8,-7),other_elbow=(3,-6),head=(1,0))
POSES['greatsword'][7].update(grip=(12,-5),angle=4,elbow=(6,-6),other_elbow=(1,-6),head=(1,1))
POSES['greatsword'][8].update(grip=(11,-8),angle=0,elbow=(6,-8),other_elbow=(0,-8))
POSES['greatsword'][9].update(grip=(9,-10),angle=-16,elbow=(4,-10),other_elbow=(-3,-10))
for kind,ps in POSES.items():
    heavy=kind=='greatsword'
    drop=deepcopy(ps[5])
    drop.update(phase='drop',ms=35 if heavy else 30,top=(4,-12 if heavy else -13),hip=(1,-7),front_knee=(7,-4),front_foot=(10 if heavy else 9,0),elbow=(7,-9),grip=(15,-9) if heavy else (13,-10),angle=6,other_elbow=(2,-8),cape=-5,head=(1,0))
    if not heavy:drop['other_hand']=(-4,-8)
    ps.insert(6,drop)


def hand_stamp(g,angle,far=False,free=False):
    sector=round(angle/45)%8
    # diagonal reference points northeast (-45), cardinal points east (0)
    diag=sector%2==1
    mat=STAMP_FREE if free else STAMP_NE if diag else STAMP_E
    turns=((sector+1)//2)%4 if diag else (sector//2)%4
    c=PixelCanvas(SIZE,PAL)
    legend={'I':'ink','D':'glove0','G':'glove1','L':'glove2','M':'glove1','H':'glove3'}
    if far:legend.update(D='far0',G='far1',L='far2',M='far1',H='glove2')
    for y,row in enumerate(mat):
        for x,v in enumerate(row):
            if v=='.':continue
            a,b=x-2,y-2
            for _ in range(turns):a,b=-b,a
            c.dot(g[0]+a,g[1]+b,legend[v])
    return c.image

def wrist_point(hand,g,e):
    """Pick a filled interior pixel on the elbow-facing edge of the palm.
    This defines a physical wrist attachment, not the weapon socket.
    """
    dx,dy=e[0]-g[0],e[1]-g[1];length=math.hypot(dx,dy) or 1
    inside=[]
    for y in range(g[1]-2,g[1]+3):
        for x in range(g[0]-2,g[0]+3):
            p=hand.getpixel((x,y))
            if p[3] and p!=rgba(PAL['ink']):
                forward=((x-g[0])*dx+(y-g[1])*dy)/length
                if forward>=0:inside.append((forward,-math.dist((x,y),e),(x,y)))
    if not inside:raise ValueError('No wrist-side palm pixel')
    return max(inside)[2]

def arm(s,e,w,far=False):
    """Taper forearm and join armor into one silhouette, then paint a cuff.
    Avoid rings around every segment and a ball at the elbow.
    """
    c=PixelCanvas(SIZE,PAL); base='steel0' if far else 'steel1'; lower='shade' if far else 'steel0'; hi='steel1' if far else 'steel2'
    def quad(a,b,r1,r2):
        n=old.norm(a,b);return [old.crosspoint(a,n,-r1),old.crosspoint(b,n,-r2),old.crosspoint(b,n,r2),old.crosspoint(a,n,r1)]
    c.poly(quad(s,e,1.6,1.2),base)
    c.poly(quad(e,w,1.3,.8),lower)
    x,y=s;c.poly([(x-2,y-1),(x-1,y-2),(x+2,y-2),(x+3,y),(x+1,y+1),(x-1,y+1)],base)
    c.outline('ink',1,'cross')
    # Small armor plane clusters, only paint inside existing armor. The cuff
    # stays metal; the brown/ochre glove is separated by this narrow seam.
    d=c.d
    def on_armor(p,col):
        if c.image.getpixel(p)[3] and c.image.getpixel(p)!=rgba(PAL['ink']):c.dot(*p,col)
    on_armor((x-1,y-1),hi);on_armor((x,y-1),hi);on_armor(old.mid(s,e),hi)
    n=old.norm(e,w)
    for side in (-1,0,1):on_armor(old.crosspoint(w,n,side),hi)
    return c.image

def render(kind,index,poses=None):
    ps=POSES[kind] if poses is None else poses
    p=ps[index];_,layers,m=old.render(kind,index,ps);d=dict(layers);a=p['angle'];two=kind=='greatsword'
    g=tuple(m['grip']);og=tuple(m['off_hand']);e=tuple(m['elbow']);oe=tuple(m['off_elbow'])
    h=hand_stamp(g,a);oh=hand_stamp(og,a if two else 90,True,not two)
    w=wrist_point(h,g,e);ow=wrist_point(oh,og,oe)
    na=arm(tuple(m['shoulder']),e,w);fa=arm(tuple(m['off_shoulder']),oe,ow,True)
    # Separate arm and hand layers; weapon is not occluded by the near arm
    # except where the helmet naturally hides part of it in a rear wind-up.
    ls=[('cape',d['cape']),('rear-leg',d['rear-leg'])]
    if not two:ls += [('far-arm',fa),('far-glove',oh)]
    ls += [('front-leg',d['front-leg']),('chest',d['chest'])]
    if two:ls += [('far-arm',fa)]
    if p['phase']=='windup':
        ls += [('near-arm',na),('weapon',d['weapon']),('head',d['head'])]
    else:ls += [('near-arm',na),('head',d['head']),('weapon',d['weapon'])]
    if two:ls += [('far-glove',oh)]
    ls += [('near-glove',h)]
    m.update(wrist=list(w),off_wrist=list(ow),hip=list(old.P(p['hip'])),hand_sector=round(a/45)%8)
    return composite([v for _,v in ls],SIZE),ls,m

def pixels(im):
    return {(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))[3]}

def check(kind,frame):
    im,layers,m=frame;d=dict(layers);w=d['weapon'];b=im.getbbox();two=kind=='greatsword';report=[]
    if not b or min(b[0],b[1],SIZE[0]-b[2],SIZE[1]-b[3])<1:raise ValueError('Frame clipping')
    if w.getbbox()[3]>ANCHOR[1]+1:raise ValueError('Weapon crosses ground')
    if set(im.getchannel('A').getdata())!={0,255}:raise ValueError('Non-binary alpha')
    for hand,limb,g,wr,e,s,armed in [('near-glove','near-arm','grip','wrist','elbow','shoulder',True),('far-glove','far-arm','off_hand','off_wrist','off_elbow','off_shoulder',two)]:
        hp=pixels(d[hand]);ap=pixels(d[limb]);wp=pixels(w);gr=tuple(m[g]);wrist=tuple(m[wr]);guard=tuple(m['guard']);elbow=tuple(m[e]);shoulder=tuple(m[s]);
        if not (wrist in hp and wrist in ap and gr in hp):raise ValueError('Disconnected palm/cuff')
        if not 3.5<=math.dist(shoulder,elbow)<=6.5 or not 1<=math.dist(elbow,wrist)<=6.5:raise ValueError('Invalid arm projection')
        contact=hp & wp;vis={q for q in hp if im.getpixel(q)==d[hand].getpixel(q)}
        if armed:
            if gr not in contact or gr not in vis or len(contact)<2:raise ValueError('No visible grip contact')
            if guard in hp:raise ValueError('Glove obscures crossguard center')
            # Guard and blade begin ahead of the central grip. Ensure no
            # overlap with the actual blade region, not only the guard socket.
            vx,vy=m['tip'][0]-m['grip'][0],m['tip'][1]-m['grip'][1];vl=math.hypot(vx,vy)
            if any(((q[0]-m['grip'][0])*vx+(q[1]-m['grip'][1])*vy)/vl>math.dist(m['grip'],m['guard'])+.5 for q in contact):raise ValueError('Glove intersects blade')
            if len(vis)/len(hp)<.55:raise ValueError('Hand is mostly hidden')
            # At least three interior leather pixels must actually survive compositing.
            leather={q for q in vis if d[hand].getpixel(q)!=rgba(PAL['ink'])}
            if len(leather)<3:raise ValueError('Fist lacks visible interior color clusters')
        report.append({'hand':hand,'armed':armed,'visible_pixels':len(vis),'total_pixels':len(hp),'handle_contact_pixels':len(contact),'wrist_overlap_pixels':len(hp&ap)})
    # The crossguard is a visible metal cluster, not just a point. The gold
    # pommel is excluded by projection along the blade axis.
    vx,vy=m['tip'][0]-m['grip'][0],m['tip'][1]-m['grip'][1];vl=math.hypot(vx,vy);g=m['guard']
    gold={rgba(PAL[c]) for c in ('gold0','gold1','gold2')}
    guard_pixels={q for q in pixels(w) if w.getpixel(q) in gold and abs(((q[0]-g[0])*vx+(q[1]-g[1])*vy)/vl)<2}
    visible_guard={q for q in guard_pixels if im.getpixel(q)==w.getpixel(q)}
    if not guard_pixels or len(visible_guard)/len(guard_pixels)<.65:raise ValueError('Crossguard unreadable')
    if guard_pixels & (pixels(d['near-glove'])|pixels(d['far-glove'])):raise ValueError('Glove overlaps metal crossguard')
    if two:
        overlap=pixels(d['near-glove'])&pixels(d['far-glove'])
        if len(overlap)>1:raise ValueError('Fists merge on the handle')
    # This benchmark has a two-pixel visor; both must remain legible.
    hd=d['head'];eye=rgba(PAL['eye']);eyes=[q for q in pixels(hd) if hd.getpixel(q)==eye]
    if any(im.getpixel(q)!=eye for q in eyes):raise ValueError('Visor hidden in profile study')
    if composite([v for _,v in layers],SIZE).tobytes()!=im.tobytes():raise ValueError('Layer mismatch')
    return {'phase':m['phase'],'hands':report,'visible_guard_pixels':len(visible_guard),'guard_pixels':len(guard_pixels),'visible_visor_pixels':len(eyes),'padding_px':min(b[0],b[1],SIZE[0]-b[2],SIZE[1]-b[3])}


def elbow_angle(a,b,c):
    u=(a[0]-b[0],a[1]-b[1]);v=(c[0]-b[0],c[1]-b[1]);n=math.hypot(*u)*math.hypot(*v)
    if not n:raise ValueError('Degenerate arm')
    return math.degrees(math.acos(max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/n))))

def validate_followthrough(kind,ps,fs):
    """Temporal gate for this grounded downward-slash study, not all attacks.
    Test both armed hands against the moving shoulder/hip and actual pixel head.
    Screen y increases downward. Do not apply to overhead blocks or thrusts.
    """
    old.validate_poses(kind,ps)
    if len(ps)!=len(fs):raise ValueError('Frame count mismatch')
    phases=[p['phase'] for p in ps];hit=phases.index('strike');follow=phases.index('follow')
    hold_name='brace' if kind=='greatsword' else 'settle'
    if phases.count(hold_name)!=1:raise ValueError('Missing low hold')
    hold=phases.index(hold_name)
    if not hit<follow<hold<len(ps)-1:raise ValueError('Invalid low hold order')
    if follow-hit>2 or sum(p['ms'] for p in ps[hit:follow])>110:raise ValueError('Delayed hand descent')
    if sum(p['ms'] for p in ps[follow:hold+1])<70:raise ValueError('Low hold too short')
    hand_keys=[('grip','shoulder','elbow','wrist')]
    if kind=='greatsword':hand_keys.append(('off_hand','off_shoulder','off_elbow','off_wrist'))
    report=[]
    for grip,shoulder,elbow,wrist in hand_keys:
        prev=fs[hit][2][grip][1]
        # The impact-to-hold hand path must not rebound upward prematurely.
        for i in range(hit+1,hold+1):
            m=fs[i][2];y=m[grip][1]
            if y<prev-1:raise ValueError(f'Premature upward rebound: {grip} frame {i}')
            prev=y
        drop=fs[follow][2][grip][1]-fs[hit][2][grip][1]
        if drop<4:raise ValueError(f'Insufficient post-impact descent: {grip} {drop}px')
        for i in range(follow,hold+1):
            _,layers,m=fs[i];head_bottom=dict(layers)['head'].getbbox()[3]-1
            y=m[grip][1];sy=m[shoulder][1];hy=m['hip'][1];ey=m[elbow][1]
            bend=elbow_angle(m[shoulder],m[elbow],m[wrist])
            if y<sy+3 or y<hy-2 or y<head_bottom:raise ValueError(f'High hand in low finish: {grip} frame {i}')
            if ey<sy+2 or not 45<=bend<=155:raise ValueError(f'Arm does not release into low finish: {grip} frame {i}')
            report.append(dict(frame=i,phase=phases[i],hand=grip,grip_y=y,shoulder_y=sy,hip_y=hy,head_bottom_y=head_bottom,elbow_y=ey,elbow_angle_deg=round(bend,1),descent_from_hit_px=y-fs[hit][2][grip][1]))
    return dict(status='PASS',scope='grounded profile downward slash only; mechanical, not aesthetic approval',hit_frame=hit,follow_frame=follow,low_hold_frame=hold,descent_time_ms=sum(p['ms'] for p in ps[hit:follow]),low_hold_ms=sum(p['ms'] for p in ps[follow:hold+1]),hands=report)

def export(kind,out,poses=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);ps=POSES[kind] if poses is None else poses;old.validate_poses(kind,ps)
    fs=[render(kind,i,ps) for i in range(len(ps))];reports=[check(kind,f) for f in fs];motion=validate_followthrough(kind,ps,fs);ims=[f[0] for f in fs];dur=[p['ms'] for p in ps]
    ims[0].save(out/'entity.png');write_gif(ims,out/'attack-east.gif',dur,scale=4,background='#737f7e');old.weapon(kind,(17,30),-45,(48,48))[0].save(out/'weapon-icon.png')
    meta=write_sheet(ims,out/'attack-east.png',dur,anchor=ANCHOR,clip_id='attack',direction='east',loop=False,sockets=[{k:v for k,v in f[2].items() if isinstance(v,list) and len(v)==2} for f in fs]);meta.update(phases=[p['phase'] for p in ps],events=[{'frame':next(i for i,p in enumerate(ps) if p['phase']=='strike'),'type':'impact_window_start'},{'frame':next(i for i,p in enumerate(ps) if p['phase']=='follow'),'type':'impact_window_end'}],layer_order_by_frame=[[k for k,_ in f[1]] for f in fs],layer_files={k:f'attack-east.layer-{k}.png' for k,_ in fs[0][1]})
    for k,name in meta['layer_files'].items():
        s=Image.new('RGBA',(SIZE[0]*len(fs),SIZE[1]))
        for i,f in enumerate(fs):s.paste(dict(f[1])[k],(i*SIZE[0],0))
        s.save(out/name)
    (out/'attack-east.json').write_text(json.dumps(meta,indent=2)+'\n');(out/'poses.json').write_text(json.dumps(ps,indent=2)+'\n')
    manifest={'schema_version':1,'alpha_policy':'binary','palette':list(PAL.values()),'assets':[{'id':kind+'-handcraft','kind':'character','file':'entity.png','size':list(SIZE),'anchor_px':list(ANCHOR),'source':'poses.json','clips':['attack-east.json'],'required_clips':[{'id':'attack','direction':'east'}]}]}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');result=audit(out/'manifest.json');(out/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    if result['status']!='PASS':raise ValueError(result['errors'])
    (out/'followthrough-report.json').write_text(json.dumps(motion,indent=2)+'\n')
    (out/'mechanical-report.json').write_text(json.dumps({'status':'PASS','scope':'rendered grip contact, visible fingers, cuff contact, separation and canvas; not visual approval','frames':reports},indent=2)+'\n')
    return fs

def scene(im,scale=4):
    bg=Image.new('RGBA',SIZE,'#737f7e');dr=ImageDraw.Draw(bg);dr.rectangle((0,ANCHOR[1]+1,SIZE[0],SIZE[1]),fill='#475453');dr.line((0,ANCHOR[1]+1,SIZE[0],ANCHOR[1]+1),fill='#a1a395');bg.alpha_composite(im)
    return bg.crop((0,0,80,57)).resize((80*scale,57*scale),Image.Resampling.NEAREST).convert('RGB')

def board(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);allf={k:export(k,out/k) for k in POSES}
    for kind,fs in allf.items():
        ps=POSES[kind];dur=[p['ms'] for p in ps];prev=[render(kind,i,LEGACY_POSES[kind]) for i in range(len(LEGACY_POSES[kind]))]
        images=[scene(f[0]) for f in fs];images[0].save(out/f'{kind}.gif',save_all=True,append_images=images[1:],duration=dur,loop=0,disposal=2,optimize=False)
        # Same-size filmstrip: keep the same crop and floor for every frame.
        crop=(0,0,80,52);scale=3;cw=(crop[2]-crop[0])*scale;ch=(crop[3]-crop[1])*scale+20
        b=Image.new('RGB',(cw*4,ch*3+24),'#202a31');dr=ImageDraw.Draw(b);dr.text((8,6),f'{kind.upper()} / V3.4 / FULL ATTACK / NO VFX',fill='white')
        for i,f in enumerate(fs):
            x=(i%4)*cw;y=24+(i//4)*ch
            bg=scene(f[0],1).crop(crop).resize((cw,ch-20),Image.Resampling.NEAREST)
            b.paste(bg,(x,y+20));dr.text((x+6,y+4),f'{i+1:02d} {ps[i]["phase"]} / {ps[i]["ms"]}ms',fill='white')
        b.save(out/f'{kind}-filmstrip.png')
        names=['strike','follow','brace' if kind=='greatsword' else 'settle','lift' if kind=='greatsword' else 'recover']
        b=Image.new('RGB',(cw*4,ch*2+28),'#202a31');dr=ImageDraw.Draw(b);dr.text((8,7),'SAME NATIVE SCALE / OLD ABOVE, REPAIRED BELOW / NO VFX',fill='white')
        for r,(poses,frames,label) in enumerate([(LEGACY_POSES[kind],prev,'V3.3'),(ps,fs,'V3.4')]):
            for j,name in enumerate(names):
                i=next(i for i,p in enumerate(poses) if p['phase']==name);f=frames[i];x=j*cw;y=28+r*ch
                b.paste(scene(f[0],1).crop(crop).resize((cw,ch-20),Image.Resampling.NEAREST),(x,y+20));dr.text((x+6,y+4),f'{label} / {name}',fill='white')
        b.save(out/f'{kind}-compare.png')
        # Weaponless review of actual rendered arm path, not a diagram.
        names=['windup','strike','drop','follow','brace' if kind=='greatsword' else 'settle']
        crop2=(20,10,62,52);w=(crop2[2]-crop2[0])*4;hh=(crop2[3]-crop2[1])*4+20
        b=Image.new('RGB',(w*5,hh+25),'#202a31');dr=ImageDraw.Draw(b);dr.text((8,7),f'{kind.upper()} / BODY ONLY / SAME GROUND ANCHOR',fill='white')
        for j,name in enumerate(names):
            i=next(i for i,p in enumerate(ps) if p['phase']==name);im=composite([v for n,v in fs[i][1] if n!='weapon'],SIZE);x=j*w
            b.paste(scene(im,1).crop(crop2).resize((w,hh-20),Image.Resampling.NEAREST),(x,45));dr.text((x+6,28),name,fill='white')
        b.save(out/f'{kind}-body-only.png')
    return allf
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',required=True,type=Path);a.add_argument('--weapon',choices=list(POSES));a.add_argument('--poses',type=Path);x=a.parse_args()
    if x.poses and not x.weapon:a.error('--poses requires --weapon')
    export(x.weapon,x.out,json.loads(x.poses.read_text()) if x.poses else None) if x.weapon else board(x.out)
