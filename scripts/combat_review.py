#!/usr/bin/env python3
"""Evidence-first review of v3 combat assets; metrics are diagnostics, not taste scores."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from combat_rig import SIZE,ANCHOR,PHASES,WEAPONS,composite,pixel_preview
from audit import audit

def open_rgba(path):
    with Image.open(path) as im:return im.convert('RGBA')
def mask(im):
    result=Image.new('RGBA',im.size,'#121820');result.putalpha(im.getchannel('A'));return result
def iou(a,b):
    a=set(i for i,x in enumerate(a.getchannel('A').getdata()) if x);b=set(i for i,x in enumerate(b.getchannel('A').getdata()) if x)
    return len(a&b)/len(a|b) if a or b else 1

def inspect_clip(meta,base):
    errors=[];notes=[];frames=meta.get('frames',[]);kind=meta.get('weapon');size=tuple(meta.get('frame_size',[]));angles=[];reach=[];vis=[]
    if kind not in WEAPONS:return {'errors':['Invalid/missing weapon geometry ID']}
    if meta.get('weapon_reach_px')!=WEAPONS[kind]['reach']:errors.append('Declared reach does not match the weapon recipe')
    if size!=SIZE or tuple(meta.get('anchor_px',[]))!=ANCHOR:errors.append('Combat canvas/anchor mismatch')
    if meta.get('phases')!=list(PHASES) or len(frames)!=len(PHASES):return {'errors':errors+['Missing or reordered attack phases']}
    if meta.get('events')!=[{'frame':3,'type':'impact_window_start'},{'frame':4,'type':'impact_window_end'}]:errors.append('Impact events do not match strike/follow-through')
    if not isinstance(meta.get('hitstop_hint_ms'),int) or not 0<=meta['hitstop_hint_ms']<=100:errors.append('Bad hitstop hint')
    sheet=open_rgba(base/meta['image']);fx=open_rgba(base/meta['fx_sheet']);layers={l['id']:open_rgba(base/l['file']) for l in meta['layer_order']}
    if fx.size!=sheet.size:errors.append('FX sheet does not match actor sheet');return {'errors':errors}
    weapon_layers=[layers[k] for k in ('back-weapon','front-weapon')]
    body_layers=[im for k,im in layers.items() if k not in ('back-weapon','front-weapon')]
    crops=[];fcs=[];bs=[];ws=[]
    for j,f in enumerate(frames):
        x,y,w,h=f['rect'];box=(x,y,x+w,y+h);im=sheet.crop(box);effect=fx.crop(box);body=composite([b.crop(box) for b in body_layers]);wp=composite([b.crop(box) for b in weapon_layers]);crops.append(im);fcs.append(effect);bs.append(body);ws.append(wp)
        for name,asset in [('actor',im),('FX',effect),('weapon',wp)]:
            b=asset.getbbox()
            if b and min(b[0],b[1],w-b[2],h-b[3])<1:errors.append(f'{j}: {name} touches border')
        for px in effect.getdata():
            if px[3] not in (0,255):errors.append(f'{j}: nonbinary FX alpha');break
        sockets=f.get('sockets_px',{});g=sockets.get('hand_main');t=sockets.get('weapon_tip');sh=sockets.get('shoulder')
        if not all(isinstance(p,list) and len(p)==2 and all(type(v)==int for v in p) and 0<=p[0]<w and 0<=p[1]<h for p in (g,t,sh)):
            errors.append(f'{j}: missing/invalid pose sockets');continue
        r=math.dist(g,t);reach.append(round(r,2));angles.append(round(math.degrees(math.atan2(t[1]-g[1],t[0]-g[0])),1))
        if abs(r-WEAPONS[kind]['reach'])>1:errors.append(f'{j}: weapon length changed ({r:.2f})')
        if not wp.getpixel(tuple(g))[3] or not wp.getpixel(tuple(t))[3]:errors.append(f'{j}: grip or tip missing in weapon raster')
        if not im.getpixel(tuple(g))[3]:errors.append(f'{j}: no visible contact at grip')
        # Approximate observable overlap, not a recognizability classifier.
        outside=sum(p[3]>0 and b[3]==0 for p,b in zip(wp.getdata(),body.getdata()));total=sum(p[3]>0 for p in wp.getdata());vis.append(round(outside/max(1,total),3))
        if j not in (3,4) and effect.getbbox():errors.append(f'{j}: unexpected FX outside active phases')
    if not fcs[3].getbbox():errors.append('No active-phase FX')
    if crops[0].tobytes()!=crops[-1].tobytes():errors.append('Ready and end pose mismatch')
    if len(set(im.tobytes() for im in crops[1:6]))<4:errors.append('Fewer than four distinct combat poses in anticipation through settle')
    if frames[2]['duration_ms']<=frames[3]['duration_ms']:errors.append('Windup must hold longer than active strike for this benchmark')
    if len(vis)>3 and vis[3]<.4:notes.append('Weapon largely inside body silhouette at strike; inspect visibility.')
    if len(angles)==8 and kind!='spear':
        swing=abs((angles[3]-angles[2]+180)%360-180)
        if swing<60:errors.append('Swing angle below reference 60-degree threshold')
    else:swing=None
    return {'errors':errors,'notes':notes,'reach_px':reach,'angle_deg':angles,'weapon_outside_body_fraction':vis,'windup_to_strike_deg':swing,'distinct_frames':len(set(im.tobytes() for im in crops))}

def review(path,out):
    path=Path(path);base=path.parent;out=Path(out);out.mkdir(parents=True,exist_ok=True);m=json.loads(path.read_text());report={'technical_audit':audit(path),'clips':[],'silhouette_pairwise_iou':[],'visual_review':'PENDING: inspect boards and playback. No automatic beauty grade.'};bodies=[];cards=[]
    for a in m['assets']:
        if a.get('kind')!='character':continue
        aid=a['id'];idle=base/f'{aid}-idle-south.json'
        if idle.exists():
            i=json.loads(idle.read_text());x,y,w,h=i['frames'][0]['rect'];b=(x,y,x+w,y+h);im=open_rgba(base/i['image']).crop(b);body=composite([open_rgba(base/l['file']).crop(b) for l in i['layer_order'] if l['id'] not in ('back-weapon','front-weapon')]);weapon=open_rgba(base/f'{aid}-weapon.png');bodies.append((aid,body));cards.append((aid,im,body,weapon))
        for clip in a.get('clips',[]):
            c=json.loads((base/clip).read_text())
            if c.get('clip_id')!='attack' or 'phases' not in c:continue
            r=inspect_clip(c,base);report['clips'].append({'asset':aid,'direction':c['direction'],**r})
    for i,(n,a) in enumerate(bodies):
        for k,b in bodies[i+1:]:report['silhouette_pairwise_iou'].append({'a':n,'b':k,'iou_same_anchor':round(iou(a,b),3),'interpretation':'manual review; not semantic distinctness'})
    if cards:
        W=192;H=520;board=Image.new('RGB',(W*len(cards),H),'#273238');d=ImageDraw.Draw(board)
        for j,(n,im,body,wp) in enumerate(cards):
            x=j*W;d.text((x+9,9),n,fill='#e4e9e2');board.paste(pixel_preview(im,3,'#4b5658'),(x,25));board.paste(pixel_preview(mask(body),2,'#bcbbaa'),(x+32,221));board.paste(pixel_preview(wp,3,'#4b5658'),(x+36,366));d.text((x+9,350),'BODY SILHOUETTE',fill='#acb5b4');d.text((x+9,491),'WEAPON GEOMETRY',fill='#acb5b4')
        board.save(out/'silhouette-board.png')
    report['status']='PASS' if report['technical_audit']['status']=='PASS' and all(not r['errors'] for r in report['clips']) and report['clips'] else 'FAIL'
    (out/'combat-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=review(a.manifest,a.out);print(r['status'],len(r['clips']),'combat clips');raise SystemExit(r['status']!='PASS')
