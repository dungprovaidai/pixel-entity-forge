#!/usr/bin/env python3
"""Grip regression tests. Visual approval remains separate."""
import unittest, tempfile, json, math
from pathlib import Path
from PIL import Image
import grip_rig as g
from audit import audit

class GripTests(unittest.TestCase):
    def test_all_contacts_and_anatomy(self):
        for preset in ('crownless-knight','scavenger-v2','dune-oracle'):
            for w,spec in g.WEAPONS.items():
                for d in g.DIRECTIONS:
                    for action,ds in g.TIMES.items():
                        for i in range(len(ds)):
                            with self.subTest(preset=preset,w=w,d=d,action=action,i=i):
                                im,l,m=g.render(w,d,action,i,preset);ld=dict(l);box=im.getbbox()
                                self.assertGreaterEqual(min(box[0],box[1],64-box[2],64-box[3]),1)
                                self.assertEqual(set(im.getchannel('A').getdata()),{0,255})
                                for arm in ('main','off'):
                                    s,e,h=[m[f'{k}_{arm}'] for k in ('shoulder','elbow','hand')]
                                    for a,b in ((s,e),(e,h)):
                                        self.assertTrue(3.8<=math.dist(a,b)<=6.2)
                                    for layer,p in ((arm+'-upper',s),(arm+'-upper',e),(arm+'-forearm',e),(arm+'-forearm',h),(arm+'-hand',h)):
                                        self.assertGreater(ld[layer].getpixel(tuple(p))[3],0)
                                for hand in ('main','off') if spec['hands']==2 else ('main',):
                                    p=tuple(m['hand_'+hand]);self.assertGreater(ld['weapon'].getpixel(p)[3],0);self.assertGreater(ld[hand+'-hand'].getpixel(p)[3],0)
                                    self.assertEqual(ld[hand+'-hand'].getpixel(tuple(m['guard']))[3],0)
                                self.assertEqual(m['hand_main'],m['handle_primary'])
                                self.assertAlmostEqual(math.dist(m['hand_main'],m['weapon_tip']),spec['reach'],delta=.8)
                                if spec['hands']==2:
                                    self.assertEqual(m['hand_off'],m['handle_secondary']);self.assertAlmostEqual(math.dist(m['hand_main'],m['hand_off']),5,delta=.8)
                                self.assertEqual(g.composite([p for _,p in l]).tobytes(),im.tobytes())
    def test_ready_transition(self):
        for w in g.WEAPONS:
            for d in g.DIRECTIONS:
                a=g.render(w,d,'idle',0)[0]
                self.assertEqual(a.tobytes(),g.render(w,d,'attack',0)[0].tobytes())
                self.assertEqual(a.tobytes(),g.render(w,d,'attack',7)[0].tobytes())
    def test_unreachable_target(self):
        with self.assertRaises(ValueError):g.solve_elbow((10,10),(25,25))
    def test_held_icon_geometry(self):
        for kind in g.WEAPONS:
            a,meta=g.weapon_geometry(kind,(16,29),-45,g.PALETTE,(48,48))
            self.assertTrue(a.getbbox()); self.assertTrue(a.getpixel(tuple(meta['handle_primary']))[3]);self.assertTrue(a.getpixel(tuple(meta['guard']))[3])
    def test_export_and_layer_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=g.export('greatsword',tmp);r=audit(p/'manifest.json');self.assertEqual(r['status'],'PASS',r['errors']);self.assertEqual(r['counts']['frames'],80)
            for a in g.TIMES:
                for d in g.DIRECTIONS:
                    m=json.loads((p/f'{a}-{d}.json').read_text());im=Image.open(p/m['image']).convert('RGBA');layers={k:Image.open(p/v).convert('RGBA') for k,v in m['layer_files'].items()}
                    for f,order in zip(m['frames'],m['layer_order_by_frame']):
                        x,y,w,h=f['rect'];box=(x,y,x+w,y+h)
                        self.assertEqual(g.composite([layers[k].crop(box) for k in order]).tobytes(),im.crop(box).tobytes())
                    if a=='attack':self.assertEqual(m['events'],[{'frame':3,'type':'impact_window_start'},{'frame':4,'type':'impact_window_end'}])

if __name__=='__main__':unittest.main(verbosity=2)
