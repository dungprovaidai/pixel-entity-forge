#!/usr/bin/env python3
"""Rebuild v2 benchmark; v1 benchmark and its compatibility tests remain unchanged."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
from pose_engine import export,PRESETS,DIRECTIONS,render,config_from,PALETTE
from creature_lab import generate,P
from review_board import board
from audit import audit
ROOT=Path(__file__).resolve().parents[1]

def generate_all(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);m=generate(out)
    for name in PRESETS:
        rec=export(name,{},out,layers=name=='crownless-knight',gifs=True);rec['source']='scripts/pose_engine.py';rec['config']=f'{name}-config.json';m['assets'].append(rec)
    m['palette']=sorted(set(P.values())|set(PALETTE.values()));(out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    images=[(a['id'],Image.open(out/a['file']).convert('RGBA')) for a in m['assets']];images=images[-3:]+images[:6];board(images,out/'contact-sheet.png',scale=5,columns=3)
    ims=[(f'{n} / {d}',render(config_from(n),'idle',d,0)[0]) for n in PRESETS for d in DIRECTIONS];board(ims,out/'direction-sheet.png',scale=4,columns=4,backgrounds=('#69786c',))
    old=ROOT/'assets/benchmark'
    images=[]
    for v1,v2 in [('scavenger','scavenger-v2'),('knight','crownless-knight'),('mage','dune-oracle')]:
        images.extend([(f'v1 {v1}',Image.open(old/f'{v1}.png').convert('RGBA')),(f'v2 {v2}',Image.open(out/f'{v2}.png').convert('RGBA'))])
    board(images,out/'before-after.png',scale=5,columns=2,backgrounds=('#69786c',))
    report=audit(out/'manifest.json',ROOT);(out/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],report['counts'],f'{len(report["warnings"])} warnings')
    if report['status']!='PASS':raise RuntimeError(report['errors'])
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();generate_all(a.out)
