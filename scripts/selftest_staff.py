import json, math, tempfile, unittest
from copy import deepcopy
from pathlib import Path
from PIL import Image
import class_combat as c

class ActiveStaffTests(unittest.TestCase):
    def setUp(self):
        self.ps=deepcopy(c.POSES['mage']);self.fs=[c.render('mage',p) for p in self.ps]
        self.release=next(p for p in self.ps if p['phase']=='cast');self.ri=self.ps.index(self.release)
        self.fx=[c.effects('mage',p,i,self.release) for i,p in enumerate(self.ps)]
    def test_staff_drives_spell(self):
        self.assertTrue(c.validate_staff_effects(self.ps,self.fs,self.fx))
        m=self.fs[self.ri][2]
        self.assertEqual(m['staff_grip'],m['near_hand'])
        self.assertEqual(m['spell_origin'],[m['staff_tip'][0]+1,m['staff_tip'][1]])
        self.assertGreater(m['spell_origin'][0]-m['near_hand'][0],20)
        self.assertGreater(self.release['staff_angle']-self.ps[2]['staff_angle'],60)
    def test_static_upright_staff_is_rejected(self):
        ps=deepcopy(self.ps);ps[self.ri]['staff_angle']=-90
        with self.assertRaisesRegex(ValueError,'orientation invalid'):
            c.validate('mage',ps,[c.render('mage',p) for p in ps])
    def test_hand_origin_is_rejected(self):
        im,layers,meta=self.fs[self.ri];m=deepcopy(meta);m['spell_origin']=m['far_hand']
        with self.assertRaisesRegex(ValueError,'socket differs'):
            c.check_frame('mage',self.release,(im,layers,m))
    def test_wrong_visual_projectile_is_rejected(self):
        fx=self.fx.copy();fx[self.ri]=c.blank();c.place_spell(fx[self.ri],self.fs[self.ri][2]['far_hand'])
        with self.assertRaisesRegex(ValueError,'released staff focus'):
            c.validate_staff_effects(self.ps,self.fs,fx)
    def test_release_independent_of_recovery(self):
        p=deepcopy(self.ps[self.ri+1]);before=c.effects('mage',p,self.ri+1,self.release)
        p['near']=(9,-14);p['staff_angle']=-50
        self.assertEqual(before.tobytes(),c.effects('mage',p,self.ri+1,self.release).tobytes())
    def test_exported_contract_and_projectile(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp);c.export('mage',out)
            m=json.loads((out/'action-east.json').read_text());e=m['emission_contract']
            self.assertEqual(e['mode'],'staff_focus');self.assertEqual(e['origin_socket'],'spell_origin')
            self.assertEqual(m['events'],[{'frame':self.ri,'type':'spell_release'}])
            with Image.open(out/e['projectile_sprite']) as im:
                self.assertEqual(im.tobytes(),c.spell_projectile().tobytes())
            with Image.open(out/'staff-cast-preview.gif') as g:self.assertEqual(g.n_frames,len(self.ps))

if __name__=='__main__':unittest.main(verbosity=2)
