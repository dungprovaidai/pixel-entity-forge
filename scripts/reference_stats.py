#!/usr/bin/env python3
"""Extract objective reference characteristics, not style transfer or image generation."""
import argparse,json
from pathlib import Path
from PIL import Image
from review_board import analyze,board,silhouette

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('png',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    im=Image.open(a.png).convert('RGBA');a.out.mkdir(parents=True,exist_ok=True);m=analyze(im);m['interpretation']='Pixel counts and palette only. Review anatomy, projection, materials and lighting visually. Do not copy a reference without rights.'
    (a.out/'reference-stats.json').write_text(json.dumps(m,indent=2)+'\n');scale=max(1,min(4,512//max(im.size)));board([('reference',im),('silhouette',silhouette(im))],a.out/'reference-board.png',scale=scale,columns=2)
if __name__=='__main__':main()
