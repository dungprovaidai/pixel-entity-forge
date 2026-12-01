#!/usr/bin/env python3
import json, tempfile, unittest
from pathlib import Path
from copy import deepcopy
from PIL import Image
import handcraft_lab as h

class HandcraftTests(unittest.TestCase):
    def test_all_rendered_contacts_and_visibility(self):
        for k,ps in h.POSES.items():
            for i,p in enumerate(ps):
                with self.subTest(weapon=k,frame=i):
                    frame=h.render(k,i);r=h.check(k,frame)
                    self.assertGreaterEqual(r['visible_visor_pixels'],2)
                    self.assertGreaterEqual(r['visible_guard_pixels']/r['guard_pixels'],.65)
                    for hand in r['hands']:
                        self.assertGreater(hand['wrist_overlap_pixels'],0)
                        if hand['armed']:
                            self.assertGreaterEqual(hand['handle_contact_pixels'],2)
                    self.assertGreaterEqual(r['padding_px'],1)
            self.assertEqual(h.render(k,0)[0].tobytes(),h.render(k,len(ps)-1)[0].tobytes())
    def test_native_stamps_octants(self):
        for far in (False,True):
            for a in range(0,360,45):
                im=h.hand_stamp((40,40),a,far);self.assertTrue(im.getpixel((40,40))[3]);self.assertLessEqual(im.getbbox()[2]-im.getbbox()[0],5);self.assertLessEqual(im.getbbox()[3]-im.getbbox()[1],5)
                self.assertTrue(all(p[3] in (0,255) for p in im.getdata()))
    def test_reject_detached_arm(self):
        im,ls,m=h.render('sword',5);bad=[(n,Image.new('RGBA',h.SIZE) if n=='near-arm' else v) for n,v in ls]
        with self.assertRaisesRegex(ValueError,'Disconnected'):h.check('sword',(h.composite([v for _,v in bad],h.SIZE),bad,m))
    def test_reject_hidden_hand(self):
        im,ls,m=h.render('sword',5);im=im.copy();im.putpixel(tuple(m['grip']),h.rgba(h.PAL['steel0']))
        with self.assertRaisesRegex(ValueError,'visible grip'):h.check('sword',(im,ls,m))
    def test_reject_guard_overlap(self):
        im,ls,m=h.render('sword',5);ls=[(n,v.copy()) for n,v in ls];dict(ls)['near-glove'].putpixel(tuple(m['guard']),h.rgba(h.PAL['glove1']))
        with self.assertRaisesRegex(ValueError,'crossguard'):h.check('sword',(h.composite([v for _,v in ls],h.SIZE),ls,m))
    def test_reject_hidden_visor(self):
        im,ls,m=h.render('greatsword',6);im=im.copy();hd=dict(ls)['head'];eyes=[q for q in h.pixels(hd) if hd.getpixel(q)==h.rgba(h.PAL['eye'])]
        for q in eyes:im.putpixel(q,h.rgba(h.PAL['shade']))
        with self.assertRaisesRegex(ValueError,'Visor hidden'):h.check('greatsword',(im,ls,m))
    def test_reproducible_exports_and_layer_recomposition(self):
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            for out in (a,b):h.export('greatsword',out)
            a,b=Path(a),Path(b);self.assertEqual({p.name for p in a.iterdir()},{p.name for p in b.iterdir()})
            for p in a.iterdir():self.assertEqual(p.read_bytes(),(b/p.name).read_bytes(),p.name)
            meta=json.loads((a/'attack-east.json').read_text());sh=Image.open(a/meta['image']).convert('RGBA')
            layers={n:Image.open(a/f).convert('RGBA') for n,f in meta['layer_files'].items()}
            for i,f in enumerate(meta['frames']):
                x,y,w,hh=f['rect'];rect=(x,y,x+w,y+hh)
                reconstructed=h.composite([layers[n].crop(rect) for n in meta['layer_order_by_frame'][i]],h.SIZE)
                self.assertEqual(sh.crop(rect).tobytes(),reconstructed.tobytes())
            self.assertEqual(json.loads((a/'audit.json').read_text())['status'],'PASS')

if __name__=='__main__':unittest.main(verbosity=2)
