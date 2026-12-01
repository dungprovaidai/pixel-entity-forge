#!/usr/bin/env python3
"""Execute deterministic generation and positive/negative asset checks."""
import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
from PIL import Image
from pixelkit import PixelCanvas, write_sheet
from render_recipe import render
from audit import audit

ROOT=Path(__file__).resolve().parents[1]
PAL={'ink':'#191722','main':'#64794e','light':'#9eae68'}

class Tests(unittest.TestCase):
    def test_native_matrix_outline(self):
        c=PixelCanvas((16,16),PAL);c.matrix(['.X.','XXX','.X.'],{'X':'main'},(6,6))
        before=c.image.getpixel((7,7));c.outline(mode='cross')
        self.assertEqual(c.image.size,(16,16));self.assertEqual(c.image.getpixel((7,7)),before)
        self.assertEqual(c.image.getpixel((7,5))[:3],(25,23,34));self.assertEqual(c.image.getpixel((0,0))[3],0)
        self.assertEqual(c.image.getbbox(),(5,5,10,10))
    def test_invalid_coordinates_color_padding(self):
        for fn in [lambda:PixelCanvas((16,16),PAL).dot(16,2,'main'),lambda:PixelCanvas((16,16),PAL).dot(2.5,2,'main'),lambda:PixelCanvas((16,16),PAL).dot(2,2,'bad'),lambda:PixelCanvas((16,16),PAL).dot(0,0,'main').outline()]:
            with self.assertRaises(ValueError):fn()
    def test_layers_sheet_recipe(self):
        recipe={'schema_version':1,'id':'sample','kind':'character','size':[16,16],'palette':PAL,'anchor_px':[8,13],'outline':{'color':'ink'},'layers':[{'id':'body','ops':[{'op':'rect','box':[6,6,9,12],'color':'main'}]},{'id':'head','ops':[{'op':'rect','box':[5,3,10,5],'color':'light'}]}], 'clips':[{'id':'idle','direction':'south','frames':[{'pose':['body','head'],'duration_ms':120,'sockets_px':{'hand':[9,9]}},{'pose':['body',{'layer':'head','offset':[0,-1]}],'duration_ms':140,'sockets_px':{'hand':[9,9]}}]}]}
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);render(recipe,t);r=audit(t/'manifest.json');self.assertEqual(r['status'],'PASS',r);self.assertEqual(r['counts']['frames'],2)
            mp=t/'sample-idle-south.json';meta=json.loads(mp.read_text());meta['frames'][1]['rect']=meta['frames'][0]['rect'];mp.write_text(json.dumps(meta));r=audit(t/'manifest.json');self.assertEqual(r['status'],'FAIL');self.assertTrue(any('Overlapping' in s for s in r['errors']))
    def test_negative_manifest(self):
        recipe=json.loads((ROOT/'assets/recipes/gemblade.json').read_text())
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);render(recipe,t);m=t/'manifest.json';original=json.loads(m.read_text());self.assertEqual(audit(m)['status'],'PASS')
            for key,val in [('size',[23,24]),('anchor_px',[100,1]),('source','../missing.py')]:
                v=copy.deepcopy(original);v['assets'][0][key]=val;m.write_text(json.dumps(v));self.assertEqual(audit(m)['status'],'FAIL')
            m.write_text(json.dumps(original));im=Image.open(t/'gemblade.png').convert('RGBA');im.putpixel((0,0),(255,0,255,128));im.save(t/'gemblade.png');r=audit(m);self.assertEqual(r['status'],'FAIL');self.assertTrue(any('Nonbinary' in s for s in r['errors']));self.assertTrue(any('outside palette' in s for s in r['errors']))
    def test_reproduce_benchmark(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);subprocess.run([sys.executable,str(ROOT/'scripts/make_benchmark.py'),'--out',str(t)],check=True)
            r=audit(t/'manifest.json',ROOT);self.assertEqual(r['status'],'PASS',r);self.assertEqual(r['counts'],{'assets':13,'sheets':10,'frames':62})
            orig=ROOT/'assets/benchmark'
            for p in t.iterdir():
                if p.suffix in ('.png','.json','.gif'):
                    self.assertTrue((orig/p.name).exists(),p.name)
                    self.assertEqual(p.read_bytes(),(orig/p.name).read_bytes(),p.name)

if __name__=='__main__':unittest.main(verbosity=2)
