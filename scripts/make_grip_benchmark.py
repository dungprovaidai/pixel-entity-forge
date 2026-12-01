#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
import grip_rig as g
import combat_rig as old
from pixelkit import pixel_preview,write_gif
from audit import audit

def create(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);reports={}
    for w in g.WEAPONS:
        p=g.export(w,out/w);r=audit(p/'manifest.json');assert r['status']=='PASS';reports[w]=r
    # Identical actor scale and fixed anchor; no FX, no resizing other than NN.
    c=old.combat_config(*old.PRESETS['crownless-knight'][:2]);before=[old.pose(c,'greatsword','east',i)[0] for i in range(8)];after=[g.render('greatsword','east','attack',i)[0] for i in range(8)]
    board=Image.new('RGB',(8*168,2*191),'#252e34');d=ImageDraw.Draw(board)
    def crop(im,box,scale):return pixel_preview(im.crop(box),scale,'#505b5c')
    for j,(title,fs) in enumerate([('V3 / LEGACY GRIP',before),('V3.1 / TWO-HAND CONTACT',after)]):
        d.text((8,j*191+5),title,fill='#e3e8e7')
        for i,im in enumerate(fs):
            board.paste(crop(im,(7,5,63,56),3),(168*i,23+j*191));d.text((168*i+5,23+j*191+155),g.PHASES[i],fill='#cbd5d4')
    board.save(out/'compare.png')
    # Compare 3 weapon classes at the impact frame, with a close-up and sockets.
    board=Image.new('RGB',(3*300,470),'#252e34');d=ImageDraw.Draw(board)
    for j,w in enumerate(g.WEAPONS):
        im,l,m=g.render(w,'east','attack',3);x=300*j;d.text((x+8,8),w.upper()+' / '+str(g.WEAPONS[w]['hands'])+' HAND(S)',fill='#edf2f0');board.paste(pixel_preview(im,4,'#505b5c'),(x+22,28))
        cx,cy=m['hand_main'];box=(cx-10,cy-10,cx+12,cy+8);zoom=crop(im,box,8);board.paste(zoom,(x+64,300));d.text((x+8,286),'HANDLE / KNUCKLES (8X)',fill='#cad5d4')
        # Annotate a separate small diagram rather than cover the sprite.
        for key,col in [('hand_main','#f2cc6e'),('hand_off','#89c7e6'),('guard','#f3f2dc')]:
            if key=='hand_off' and g.WEAPONS[w]['hands']==1:continue
            px,py=m[key];X=x+64+(px-box[0])*8+4;Y=300+(py-box[1])*8+4
            if 0<=px-box[0]<22 and 0<=py-box[1]<18:d.ellipse((X-3,Y-3,X+3,Y+3),outline=col,width=2)
        d.text((x+8,449),'Yellow: main  Blue: off  White: guard',fill='#d0dbd8')
    board.save(out/'grip-detail.png')
    board=Image.new('RGB',(8*168,4*191),'#252e34');d=ImageDraw.Draw(board)
    for j,dir in enumerate(g.DIRECTIONS):
        d.text((8,j*191+5),dir.upper(),fill='#e4e9e2')
        for i in range(8):board.paste(crop(g.render('greatsword',dir,'attack',i)[0],(4,3,60,59),3),(i*168,j*191+23))
    board.save(out/'directions.png')
    # Synchronized comparison, no VFX. Same timeline for comparison only.
    fs=[]
    for a,b in zip(before,after):
        q=Image.new('RGB',(512,280),'#252e34');dd=ImageDraw.Draw(q);dd.text((8,5),'V3  OLD GRIP',fill='white');dd.text((264,5),'V3.1  NEW GRIP',fill='white');q.paste(pixel_preview(a,4,'#505b5c'),(0,24));q.paste(pixel_preview(b,4,'#505b5c'),(256,24));fs.append(q)
    fs[0].save(out/'compare.gif',save_all=True,append_images=fs[1:],duration=g.TIMES['attack'],loop=0,disposal=2,optimize=False)
    (out/'audit.json').write_text(json.dumps(reports,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);create(p.parse_args().out)
