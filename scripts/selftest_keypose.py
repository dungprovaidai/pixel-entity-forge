#!/usr/bin/env python3
import json, math, tempfile, unittest
from copy import deepcopy
from pathlib import Path
from PIL import Image, ImageChops
import keypose_lab as k
from audit import audit
from combat_rig import composite

class KeyposeTests(unittest.TestCase):
    def test_contacts_and_ground(self):
        for kind,ps in k.POSES.items():
            for i,p in enumerate(ps):
                with self.subTest(kind=kind,frame=i):
                    im,l,m=k.render(kind,i);k.check_frame(kind,(im,l,m));ld=dict(l);w=ld['weapon'];box=im.getbbox()
                    self.assertGreaterEqual(min(box[0],box[1],k.SIZE[0]-box[2],k.SIZE[1]-box[3]),1)
                    self.assertLessEqual(w.getbbox()[3],k.ANCHOR[1]+1)
                    self.assertEqual(set(im.getchannel('A').getdata()),{0,255})
                    for a,b in [('shoulder','elbow'),('elbow','grip'),('off_shoulder','off_elbow'),('off_elbow','off_hand')]:self.assertTrue(3.5<=math.dist(m[a],m[b])<=6.5)
                    for glove,limb,key in [('near-glove','near-arm','grip')]+([('far-glove','far-arm','off_hand')] if kind=='greatsword' else []):
                        xy=tuple(m[key]);self.assertGreater(w.getpixel(xy)[3],0)
                        self.assertGreater(ld[limb].getpixel(xy)[3],0)
                        self.assertGreater(ld[glove].getpixel(xy)[3],0)
                        self.assertEqual(im.getpixel(xy),ld[glove].getpixel(xy))
                        self.assertEqual(ld[glove].getpixel(tuple(m['guard']))[3],0)
                    if kind=='greatsword':
                        self.assertEqual(m['off_grip'],m['off_hand'])
                        self.assertAlmostEqual(math.dist(m['grip'],m['off_hand']),5,delta=.8)
                        self.assertEqual(ld['near-glove'].getpixel(tuple(m['off_hand']))[3],0)
                    self.assertAlmostEqual(math.dist(m['grip'],m['tip']),23 if kind=='greatsword' else 17,delta=.8)
                    self.assertEqual(composite([v for _,v in l],k.SIZE).tobytes(),im.tobytes())
    def test_pose_changes_without_weapon(self):
        def body(kind,i):return composite([v for n,v in k.render(kind,i)[1] if n!='weapon'],k.SIZE).getchannel('A')
        for kind,ps in k.POSES.items():
            k.validate_poses(kind,ps);i=next(i for i,p in enumerate(ps) if p['phase']=='strike');j=next(i for i,p in enumerate(ps) if p['phase']=='follow')
            self.assertTrue(ImageChops.difference(body(kind,0),body(kind,i)).getbbox())
            self.assertTrue(ImageChops.difference(body(kind,0),body(kind,j)).getbbox())
            self.assertEqual(k.render(kind,0)[0].tobytes(),k.render(kind,len(ps)-1)[0].tobytes())
            self.assertEqual(ps[i]['rear_foot'],ps[j]['rear_foot'])
        self.assertGreater(sum(p['ms'] for p in k.HEAVY),sum(p['ms'] for p in k.SWORD))
    def test_reject_bad_pose_contract(self):
        p=deepcopy(k.SWORD);p[1]['ms']=0
        with self.assertRaises(ValueError):k.validate_poses('sword',p)
        p=deepcopy(k.SWORD);p[-1]['grip']=(3,-10)
        with self.assertRaises(ValueError):k.validate_poses('sword',p)
        p=deepcopy(k.SWORD);p[1]['rear_foot']=(-6,2)
        with self.assertRaises(ValueError):k.validate_poses('sword',p)
        p=deepcopy(k.SWORD);p[1]['grip']=(40,-30)
        with self.assertRaises(ValueError):k.render('sword',1,p)
    def test_export_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            for kind in k.POSES:
                path=Path(tmp)/kind;frames=k.export(kind,path);r=audit(path/'manifest.json');self.assertEqual(r['status'],'PASS',r['errors']);meta=json.loads((path/'attack-east.json').read_text());sheet=Image.open(path/meta['image']).convert('RGBA');ls={n:Image.open(path/f).convert('RGBA') for n,f in meta['layer_files'].items()};ps=json.loads((path/'poses.json').read_text());k.validate_poses(kind,ps)
                for i,fr in enumerate(meta['frames']):
                    x,y,w,h=fr['rect'];box=(x,y,x+w,y+h)
                    self.assertEqual(composite([ls[n].crop(box) for n in meta['layer_order_by_frame'][i]],k.SIZE).tobytes(),sheet.crop(box).tobytes());self.assertEqual(k.render(kind,i,ps)[0].tobytes(),frames[i][0].tobytes())
                self.assertEqual(meta['phases'][meta['events'][0]['frame']],'strike');self.assertEqual(meta['phases'][meta['events'][1]['frame']],'follow')
    def test_different_timing_and_measured_reach(self):
        for kind,poses in k.POSES.items():
            phases=[p['phase'] for p in poses];self.assertEqual(phases[phases.index('strike')-1],'cut');self.assertLess(poses[phases.index('strike')]['ms'],poses[phases.index('windup')]['ms'])
            for a,b in zip(poses,poses[1:]):
                delta=abs((b['angle']-a['angle']+180)%360-180);self.assertLessEqual(delta,90)
if __name__=='__main__':unittest.main(verbosity=2)
