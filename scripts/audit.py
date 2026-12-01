#!/usr/bin/env python3
"""Audit PNG assets, animation rectangles, palettes, anchors and source paths.
This is technical QA, not artistic approval or engine integration testing.
"""
import argparse,json,hashlib,re
from pathlib import Path
from PIL import Image
from pixelkit import rgba


def audit(manifest_path, source_root=None):
    manifest_path=Path(manifest_path).resolve();root=manifest_path.parent
    source_root=Path(source_root).resolve() if source_root else root
    errors=[];warnings=[];counts={'assets':0,'sheets':0,'frames':0};details=[]
    def err(label,msg):errors.append(f'{label}: {msg}')
    def warn(label,msg):warnings.append(f'{label}: {msg}')
    def path_at(base,relative):
        if not isinstance(relative,str) or not relative or Path(relative).is_absolute():raise ValueError('Expected relative path')
        p=(base/relative).resolve();p.relative_to(base)
        if not p.is_file():raise ValueError(f'Missing file {relative}')
        return p
    def dim(d):
        if not isinstance(d,list) or len(d)!=2 or any(type(v)!=int or v<=0 for v in d):raise ValueError('Invalid dimensions')
        return tuple(d)
    def point(p,size):
        return isinstance(p,list) and len(p)==2 and all(type(x)==int for x in p) and all(0<=x<=b for x,b in zip(p,size))
    def colors(p):
        if not isinstance(p,list) or not p:raise ValueError('Missing palette')
        return {rgba(c)[:3] for c in p}
    def image(path):
        with Image.open(path) as i:
            if i.format!='PNG' or getattr(i,'n_frames',1)!=1:raise ValueError('Expected static PNG')
            if i.width*i.height>64_000_000:raise ValueError('Image exceeds audit pixel budget')
            return i.convert('RGBA')
    def inspect(im,pal,label,allow_edge=False):
        used={c for count,c in im.getcolors(maxcolors=im.width*im.height)};visible={p[:3] for p in used if p[3]};bounds=im.getbbox()
        if not bounds:err(label,'Blank image/frame')
        if any(p[3] not in (0,255) for p in used):err(label,'Nonbinary alpha in base art')
        unexpected=visible-pal
        if unexpected:err(label,'Colors outside palette: '+','.join('#'+bytes(c).hex() for c in sorted(unexpected)[:12]))
        if bounds and not allow_edge and (bounds[0]==0 or bounds[1]==0 or bounds[2]==im.width or bounds[3]==im.height):warn(label,'Visible pixels touch border; inspect clipping and intended padding')
        return {'visible_colors':len(visible),'bounds_px':list(bounds) if bounds else None}
    try:
        m=json.loads(manifest_path.read_text())
        if m.get('schema_version')!=1 or m.get('alpha_policy')!='binary':raise ValueError('Expected schema_version=1, alpha_policy=binary')
        pal=colors(m['palette']);assets=m['assets']
        if not isinstance(assets,list) or not assets:raise ValueError('Empty asset catalog')
    except Exception as e:
        return {'status':'FAIL','counts':counts,'errors':[str(e)],'warnings':warnings,'details':details}
    seen=set()
    for a in assets:
        label=str(a.get('id','?')) if isinstance(a,dict) else '?'
        try:
            if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,79}',label):raise ValueError('Invalid asset id')
            if label in seen:raise ValueError('Duplicate asset id')
            seen.add(label);counts['assets']+=1
            if a.get('kind') not in ['character','monster','boss','equipment','prop']:raise ValueError('Invalid kind')
            size=dim(a['size']);anchor=a['anchor_px']
            if not point(anchor,size):raise ValueError('Invalid anchor')
            path_at(source_root,a['source'])
            image_palette=colors(a['palette']) if 'palette' in a else pal
            im=image(path_at(root,a['file']))
            if im.size!=size:err(label,f'Expected {size}, got {im.size}')
            details.append({'id':label,**inspect(im,image_palette,label,bool(a.get('allow_edge',False)))})
            clip_ids=set()
            for cfile in a.get('clips',[]):
                cp=path_at(root,cfile);meta=json.loads(cp.read_text());clip=label+'/'+str(meta.get('clip_id','?'))+'/'+str(meta.get('direction','?'))
                if meta.get('schema_version')!=1 or type(meta.get('loop'))!=bool:raise ValueError(f'{clip}: invalid clip metadata')
                if clip in clip_ids:raise ValueError(f'{clip}: duplicate clip')
                clip_ids.add(clip);counts['sheets']+=1
                if dim(meta['frame_size'])!=size:err(clip,'Frame size differs from native asset canvas')
                if meta.get('anchor_px')!=anchor:err(clip,'Anchor differs from asset anchor')
                sh=image(path_at(cp.parent,meta['image']));rects=[];hashes=[]
                frames=meta.get('frames')
                if not isinstance(frames,list) or len(frames)<2:raise ValueError(f'{clip}: expected at least 2 frames')
                for n,f in enumerate(frames):
                    counts['frames']+=1;fl=f'{clip}/frame-{n}'
                    rect=f['rect']
                    if len(rect)!=4 or any(type(v)!=int for v in rect):raise ValueError(f'{fl}: bad rect')
                    x,y,w,h=rect
                    if (w,h)!=size or min(x,y)<0 or x+w>sh.width or y+h>sh.height:err(fl,'Frame out of sheet bounds or wrong frame size');continue
                    if any(x<xx+ww and x+w>xx and y<yy+hh and y+h>yy for xx,yy,ww,hh in rects):err(fl,'Overlapping frame rectangle')
                    rects.append(rect)
                    if type(f.get('duration_ms'))!=int or f['duration_ms']<=0:err(fl,'Invalid duration')
                    for k,p in f.get('sockets_px',{}).items():
                        if not point(p,size):err(fl,f'Invalid socket {k}')
                    fi=sh.crop((x,y,x+w,y+h));inspect(fi,image_palette,fl,bool(a.get('allow_edge',False)));hashes.append(hashlib.sha256(fi.tobytes()).hexdigest())
                if len(set(hashes))<len(hashes):warn(clip,f'{len(set(hashes))}/{len(hashes)} unique frames (holds may be intentional)')
                if 'events' in meta:
                    if not isinstance(meta['events'],list):raise ValueError(f'{clip}: invalid events')
                    for ev in meta['events']:
                        if type(ev.get('frame'))!=int or not 0<=ev['frame']<len(frames) or not isinstance(ev.get('type'),str) or not ev['type']:
                            err(clip,'Event index/type invalid')
                if 'layer_order' in meta:
                    order=meta['layer_order']; names=set(); combined=Image.new('RGBA',sh.size)
                    if not isinstance(order,list) or not order:raise ValueError(f'{clip}: empty layer order')
                    for lr in order:
                        name=lr['id']
                        if not isinstance(name,str) or not name or name in names:raise ValueError(f'{clip}: duplicate/invalid layer ID')
                        names.add(name);li=image(path_at(cp.parent,lr['file']))
                        if li.size!=sh.size:raise ValueError(f'{clip}/{name}: layer size differs from sheet')
                        used={c for _,c in li.getcolors(maxcolors=li.width*li.height)}
                        if any(c[3] not in (0,255) for c in used):err(clip+'/'+name,'Nonbinary alpha in layer')
                        if any(c[3] and c[:3] not in image_palette for c in used):err(clip+'/'+name,'Unexpected layer palette color')
                        combined.alpha_composite(li)
                    # RGB below zero alpha has no visual meaning. Compare premultiplied bytes.
                    if combined.convert('RGBa').tobytes()!=sh.convert('RGBa').tobytes():err(clip,'Layer recomposition differs from exported sheet')
            for req in a.get('required_clips',[]):
                if label+'/'+str(req['id'])+'/'+str(req['direction']) not in clip_ids:err(label,f"Missing required clip {req['id']}/{req['direction']}")
        except Exception as e:err(label,str(e))
    return {'status':'PASS' if not errors else 'FAIL','counts':counts,'errors':errors,'warnings':warnings,'details':details}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--source-root',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
    report=audit(a.manifest,a.source_root)
    if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='details'},indent=2));raise SystemExit(report['status']!='PASS')
