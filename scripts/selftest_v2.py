#!/usr/bin/env python3
"""Test v2 rig, export, patch operations, coverage and negative layer/event cases."""
import hashlib,json,copy,tempfile,unittest
from pathlib import Path
from PIL import Image
from pose_engine import PRESETS,DIRECTIONS,ACTIONS,render,export,config_from,PALETTE
from audit import audit
from cluster_edit import edit,comparison
from creature_lab import generate
from review_board import analyze,review

ROOT=Path(__file__).resolve().parents[1]
class V2Tests(unittest.TestCase):
    def test_all_equipment_pose_combinations(self):
        count=0
        for preset in PRESETS:
            for weapon in ('none','lantern','sword','staff','dagger','axe'):
                c=config_from(preset,{'weapon':weapon})
                for direction in DIRECTIONS:
                    for action,(durations,loop) in ACTIONS.items():
                        for f in range(len(durations)):
                            im,layers,sockets=render(c,action,direction,f);self.assertEqual(im.size,(32,32));bbox=im.getbbox()
                            self.assertTrue(bbox and min(bbox[0],bbox[1],32-bbox[2],32-bbox[3])>=1,(preset,weapon,direction,action,f,bbox))
                            out=Image.new('RGBA',im.size)
                            for name,layer in layers:out.alpha_composite(layer)
                            self.assertEqual(out.convert('RGBa').tobytes(),im.convert('RGBa').tobytes());self.assertTrue(all(0<=x<32 and 0<=y<32 for x,y in sockets.values()))
                            count+=1
        self.assertEqual(count,2232)
    def test_direction_and_pose_not_static(self):
        for n in PRESETS:
            c=config_from(n)
            frames=[render(c,'idle',d,0)[0].tobytes() for d in DIRECTIONS];self.assertEqual(len(set(frames)),4)
            for d in DIRECTIONS:
                for act in ('idle','walk','attack','run'):
                    hashes={render(c,act,d,f)[0].tobytes() for f in range(len(ACTIONS[act][0]))}
                    self.assertGreaterEqual(len(hashes),3,(n,d,act))
                sockets={tuple(render(c,'attack',d,f)[2]['hand_main']) for f in range(6)};self.assertGreaterEqual(len(sockets),4)
    def test_custom_layer_and_matrix(self):
        c=config_from('scavenger-v2',{'head':'hood','outfit':'armor','weapon':'axe','build':'heavy','cape':True,'cloth':'teal','palette_override':{'steel_light':'#d9e0e3'}})
        im,ls,_=render(c,'walk','east',3);self.assertIn('weapon',[n for n,_ in ls]);self.assertEqual(im.mode,'RGBA')
        from pose_engine import HEADS
        rows=list(HEADS['hood']['south']);rows[6]=rows[6].replace('K','E');c['head_matrices']={'south':rows};im2=render(c)[0];self.assertNotEqual(im2.tobytes(),render({k:v for k,v in c.items() if k!='head_matrices'})[0].tobytes())
    def test_invalid_config(self):
        for cfg in ({'weapon':'magic'},{'cape':'yes'},{'head_matrices':{'east':['.']}},{'palette_override':{'invalid':'#111111'}}):
            with self.assertRaises(ValueError):config_from('scavenger-v2',cfg)
    def test_export_coverage_layer_event_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);r=export('crownless-knight',{},p,layers=True);m={'schema_version':1,'alpha_policy':'binary','palette':list(PALETTE.values()),'assets':[r]};mp=p/'manifest.json';mp.write_text(json.dumps(m));report=audit(mp);self.assertEqual(report['status'],'PASS',report['errors']);self.assertEqual(report['counts'],{'assets':1,'sheets':24,'frames':124})
            meta_path=p/'crownless-knight-attack-east.json';meta=json.loads(meta_path.read_text());bad=copy.deepcopy(meta);bad['events'][0]['frame']=999;meta_path.write_text(json.dumps(bad));self.assertTrue(any('Event index' in e for e in audit(mp)['errors']));meta_path.write_text(json.dumps(meta))
            lr=p/meta['layer_order'][-1]['file'];old=lr.read_bytes();im=Image.open(lr).convert('RGBA');im.putpixel((0,0),(25,23,34,255));im.save(lr);self.assertTrue(any('recomposition' in e for e in audit(mp)['errors']));lr.write_bytes(old)
            m['assets'][0]['clips'].remove('crownless-knight-attack-east.json');mp.write_text(json.dumps(m));self.assertTrue(any('Missing required clip' in e for e in audit(mp)['errors']));m['assets'][0]['clips'].append('crownless-knight-attack-east.json');mp.write_text(json.dumps(m))
            rr=review(mp,'crownless-knight',p/'review','attack','east');self.assertEqual(len(rr['clips']),1);self.assertEqual(rr['visual_verdict'],'NOT REVIEWED');self.assertTrue((p/'review/native-1x.png').is_file())
    def test_patch_and_negative(self):
        im=Image.new('RGBA',(16,16));im.putpixel((6,6),(25,23,34,255));r={'schema_version':1,'size':[16,16],'source_rgba_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'patches':[{'origin':[6,6],'rows':['-X'],'legend':{'X':'#ffffff'}}]};after=edit(im,r);self.assertEqual(after.getpixel((6,6))[3],0);self.assertEqual(after.getpixel((7,6)),(255,255,255,255));self.assertEqual(comparison(im,after)[1],2)
        bad=copy.deepcopy(r);bad['patches'][0]['origin']=[15,15]
        with self.assertRaises(ValueError):edit(im,bad)
        bad=copy.deepcopy(r);bad['source_rgba_sha256']='fake'
        with self.assertRaises(ValueError):edit(im,bad)
    def test_creatures(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);generate(p);r=audit(p/'manifest.json',ROOT);self.assertEqual(r['status'],'PASS',r['errors']);self.assertEqual(r['counts'],{'assets':6,'sheets':5,'frames':36});self.assertFalse(any('border' in w for w in r['warnings']))
    def test_shipped_benchmark(self):
        r=audit(ROOT/'assets/benchmark-v2/manifest.json',ROOT);self.assertEqual(r['status'],'PASS',r['errors']);self.assertEqual(r['counts'],{'assets':9,'sheets':77,'frames':408});self.assertFalse(any('border' in w for w in r['warnings']))

if __name__=='__main__':unittest.main(verbosity=2)
