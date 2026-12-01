#!/usr/bin/env python3
"""Run deterministic v3 reference checks without network or a GPU."""
import unittest,tempfile,json,copy,math
from pathlib import Path
from PIL import Image
import combat_rig as c
import beast_combat as beast
from combat_review import inspect_clip,mask,iou
from audit import audit

class Tests(unittest.TestCase):
    def test_all_presets_directions_frames(self):
        count=0
        for name,(p,o,k) in c.PRESETS.items():
            cfg=c.combat_config(p,o)
            for d in c.DIRECTIONS:
                for action in c.CLIPS:
                    frames,fx,ds=c.build_clip(cfg,k,d,action)
                    for (im,parts,sockets,weapon),effect in zip(frames,fx):
                        count+=1;self.assertEqual(im.size,c.SIZE);self.assertEqual(c.composite([x for _,x in parts]).tobytes(),im.tobytes())
                        for v in (im,weapon,effect):
                            b=v.getbbox();self.assertTrue(not b or min(b[0],b[1],64-b[2],64-b[3])>=1)
                            self.assertLessEqual(set(v.getchannel('A').getdata()),{0,255})
                        g,t=sockets['hand_main'],sockets['weapon_tip'];self.assertLessEqual(abs(math.dist(g,t)-c.WEAPONS[k]['reach']),1)
                        self.assertTrue(weapon.getpixel(tuple(g))[3]);self.assertTrue(weapon.getpixel(tuple(t))[3])
        self.assertEqual(count,528)
    def test_ready_transition(self):
        for p,o,k in c.PRESETS.values():
            cfg=c.combat_config(p,o)
            for d in c.DIRECTIONS:
                a=c.pose(cfg,k,d,0,'idle')[0].tobytes();self.assertEqual(a,c.pose(cfg,k,d,0)[0].tobytes());self.assertEqual(a,c.pose(cfg,k,d,7)[0].tobytes())
    def test_all_weapon_geometry_angles(self):
        for k in c.WEAPONS:
            for deg in range(-180,180,15):
                w,t,p=c.geometry(k,(32,32),deg,c.PALETTE);self.assertTrue(w.getpixel((32,32))[3]);self.assertTrue(w.getpixel(t)[3]);self.assertLessEqual(abs(math.dist((32,32),t)-c.WEAPONS[k]['reach']),1)
    def test_icon_shapes_not_recolors(self):
        masks=[mask(c.icon(k)) for k in c.WEAPONS]
        self.assertEqual(len({m.tobytes() for m in masks}),len(c.WEAPONS))
    def test_silhouette_profiles(self):
        ms=[]
        for p,o,k in c.PRESETS.values():
            _,parts,_,_=c.pose(c.combat_config(p,o),k,'south',0,'idle');ms.append(mask(c.composite([im for n,im in parts if n not in ('front-weapon','back-weapon')])) )
        self.assertEqual(len({m.tobytes() for m in ms}),4)
        # Pairwise overlap is reported for inspection, not a beauty threshold.
    def test_hound(self):
        for d in ('east','west'):
            for action,(ds,loop) in beast.DURATIONS.items():
                frames=[beast.render(action,i,d)[0] for i in range(len(ds))]
                for f in frames:
                    b=f.getbbox();self.assertGreaterEqual(min(b[0],b[1],64-b[2],48-b[3]),1)
                if action=='attack':self.assertEqual(frames[0].tobytes(),frames[-1].tobytes());self.assertGreaterEqual(len({x.tobytes() for x in frames}),7)
    def test_export_review_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);preset,over,kind=c.PRESETS['crownless-knight'];dirs=('east',);acts=('attack',)
            for sub in ('a','b'):
                q=p/sub;rec=c.export(preset,over,kind,q,'test-knight',actions=acts,directions=dirs)
                (q/'manifest.json').write_text(json.dumps({'schema_version':1,'alpha_policy':'binary','palette':sorted(set(c.PALETTE.values())),'assets':[rec]}))
                self.assertEqual(audit(q/'manifest.json')['status'],'PASS')
            a=p/'a';b=p/'b';meta=json.loads((a/'test-knight-attack-east.json').read_text());self.assertFalse(inspect_clip(meta,a)['errors'])
            for file in a.iterdir():self.assertEqual(file.read_bytes(),(b/file.name).read_bytes(),file.name)
            with Image.open(a/'test-knight-weapon.png') as i:self.assertEqual(i.convert('RGBA').tobytes(),c.icon(kind).tobytes())
            bad=copy.deepcopy(meta);bad['events'][0]['frame']=2;self.assertTrue(inspect_clip(bad,a)['errors'])
            bad=copy.deepcopy(meta);bad['phases'][3]='idle';self.assertTrue(inspect_clip(bad,a)['errors'])
            bad=copy.deepcopy(meta);bad['weapon_reach_px']=3;self.assertTrue(inspect_clip(bad,a)['errors'])
            bad=copy.deepcopy(meta);bad['frames'][3]['sockets_px']['weapon_tip']=bad['frames'][3]['sockets_px']['hand_main'];self.assertTrue(inspect_clip(bad,a)['errors'])
            fx_path=a/meta['fx_sheet'];fx=Image.open(fx_path).convert('RGBA');fx.putpixel((0,0),(255,255,255,255));fx.save(fx_path);self.assertTrue(inspect_clip(meta,a)['errors'])

if __name__=='__main__':unittest.main(verbosity=2)
