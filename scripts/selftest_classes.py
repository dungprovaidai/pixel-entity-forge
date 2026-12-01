import unittest, tempfile, json
from pathlib import Path
from copy import deepcopy
from PIL import Image
import class_combat as c

class ClassTests(unittest.TestCase):
    def frames(self,kind,ps):return [c.render(kind,p) for p in ps]
    def test_all_authored_clips(self):
        for k,ps in c.POSES.items():
            fs=self.frames(k,ps);self.assertEqual(len(c.validate(k,ps,fs)),9)
            self.assertEqual(fs[0][0].tobytes(),fs[-1][0].tobytes())
            self.assertGreaterEqual(len({f[0].tobytes() for f in fs}),7)
    def test_bow_nock_must_follow_hand(self):
        p=deepcopy(c.POSES['bow'][4]);p['near']=(2,-18)
        with self.assertRaisesRegex(ValueError,'nock and string'):c.check_frame('bow',p,c.render('bow',p))
    def test_bow_string_ends_must_attach(self):
        p=c.POSES['bow'][4];im,ls,m=c.render('bow',p);d=dict(ls);d['attachment']=d['attachment'].copy();d['attachment'].putpixel(tuple(m['bow_top']),(0,0,0,0));ls=list(d.items())
        with self.assertRaisesRegex(ValueError,'string end disconnected'):c.check_frame('bow',p,(c.comp(ls),ls,m))
    def test_bow_release_and_fixed_arrow(self):
        ps=c.POSES['bow'];r=next(p for p in ps if p['phase']=='release');lengths=[]
        for i,p in enumerate(ps):
            _,ls,_=c.render('bow',p);a=dict(ls)['arrow'];fx=c.effects('bow',p,i,r)
            if p['nocked']:lengths.append(a.getbbox()[2]-a.getbbox()[0]);self.assertIsNone(fx.getbbox())
            else:self.assertIsNone(a.getbbox())
            if p['phase'] in ('release','recoil'):lengths.append(fx.getbbox()[2]-fx.getbbox()[0])
        self.assertEqual(set(lengths),{20})
    def test_reloaded_arrow_after_release_is_rejected(self):
        ps=deepcopy(c.POSES['bow']);ps[5]['nocked']=True;ps[5]['draw']=13
        with self.assertRaisesRegex(ValueError,'release timeline'):c.validate('bow',ps,self.frames('bow',ps))
    def test_shield_back_handle(self):
        p=c.POSES['shield'][5];im,ls,m=c.render('shield',p);d=dict(ls);d['attachment']=c.blank();ls=list(d.items())
        with self.assertRaisesRegex(ValueError,'rear grip detached'):c.check_frame('shield',p,(c.comp(ls),ls,m))
    def test_shield_raise_bash_lower(self):
        ps=deepcopy(c.POSES['shield']);ps[7]['near']=ps[2]['near']
        with self.assertRaisesRegex(ValueError,'Shield raise'):c.validate('shield',ps,self.frames('shield',ps))
    def test_mage_must_lower_arm_after_cast(self):
        ps=deepcopy(c.POSES['mage']);ps[5]['near']=ps[4]['near']
        with self.assertRaisesRegex(ValueError,'Casting arm'):c.validate('mage',ps,self.frames('mage',ps))
    def test_exports_and_events(self):
        for k,ps in c.POSES.items():
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);c.export(k,root);m=json.loads((root/'action-east.json').read_text());a=json.loads((root/'audit.json').read_text())
                self.assertEqual(a['status'],'PASS');self.assertEqual(a['counts'],{'assets':2,'sheets':1,'frames':9})
                self.assertEqual([e['type'] for e in m['events']],list(c.EVENTS[k].values()))
                self.assertEqual([f['duration_ms'] for f in m['frames']],[p['ms'] for p in ps])
                with Image.open(root/'optional-fx.png') as fx:self.assertEqual(fx.size,(720,64))
                with Image.open(root/'equipment-icon.png') as icon:self.assertEqual(icon.size,(40,40) if k=='mage' else (32,32))
                with Image.open(root/'action-east.png') as sh:self.assertEqual(sh.size,(720,64))
    def test_deterministic_and_json_round_trip(self):
        for k,ps in c.POSES.items():
            rt=json.loads(json.dumps(ps))
            self.assertEqual([x[0].tobytes() for x in self.frames(k,ps)],[x[0].tobytes() for x in self.frames(k,rt)])
            c.validate(k,rt,self.frames(k,rt))

if __name__=='__main__':unittest.main(verbosity=2)
