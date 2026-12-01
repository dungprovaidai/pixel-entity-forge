#!/usr/bin/env python3
"""Regression for overhead hand carry-over after a grounded downward slash."""
import unittest, tempfile, json
from pathlib import Path
from copy import deepcopy
from PIL import Image
import handcraft_lab as h

class FollowthroughTests(unittest.TestCase):
    def frames(self,kind,ps):
        return [h.render(kind,i,ps) for i in range(len(ps))]
    def test_repaired_clips_have_real_low_hold(self):
        for k,ps in h.POSES.items():
            fs=self.frames(k,ps)
            for f in fs:h.check(k,f)
            r=h.validate_followthrough(k,ps,fs)
            self.assertLessEqual(r['descent_time_ms'],110)
            self.assertGreaterEqual(r['low_hold_ms'],70)
            self.assertEqual(len(r['hands']),4 if k=='greatsword' else 2)
            for hand in r['hands']:
                self.assertGreaterEqual(hand['descent_from_hit_px'],4)
                self.assertGreaterEqual(hand['grip_y'],hand['shoulder_y']+3)
                self.assertGreaterEqual(hand['grip_y'],hand['hip_y']-2)
            self.assertEqual(fs[0][0].tobytes(),fs[-1][0].tobytes())
    def test_previous_version_passes_grip_but_fails_motion(self):
        for k,ps in h.LEGACY_POSES.items():
            fs=self.frames(k,ps)
            for f in fs:h.check(k,f)
            with self.assertRaisesRegex(ValueError,'Premature|High hand|Insufficient|Arm does not release'):
                h.validate_followthrough(k,ps,fs)
    def test_delay_is_rejected(self):
        ps=deepcopy(h.POSES['sword']);ps[6]['ms']=250
        with self.assertRaisesRegex(ValueError,'Delayed'):
            h.validate_followthrough('sword',ps,self.frames('sword',ps))
    def test_short_low_hold_is_rejected(self):
        ps=deepcopy(h.POSES['greatsword']);ps[7]['ms']=20;ps[8]['ms']=20
        with self.assertRaisesRegex(ValueError,'Low hold too short'):
            h.validate_followthrough('greatsword',ps,self.frames('greatsword',ps))
    def test_actual_high_heavy_brace_rejected(self):
        ps=deepcopy(h.POSES['greatsword']);ps[8]=deepcopy(h.LEGACY_POSES['greatsword'][7]);fs=self.frames('greatsword',ps)
        h.check('greatsword',fs[8])
        with self.assertRaisesRegex(ValueError,'Premature|High hand|Insufficient'):
            h.validate_followthrough('greatsword',ps,fs)
    def test_export_reports_and_timing(self):
        for k,ps in h.POSES.items():
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp);fs=h.export(k,out);r=json.loads((out/'followthrough-report.json').read_text());m=json.loads((out/'attack-east.json').read_text())
                self.assertEqual(r['status'],'PASS');self.assertEqual(m['phases'],[p['phase'] for p in ps]);self.assertEqual([f['duration_ms'] for f in m['frames']],[p['ms'] for p in ps]);self.assertEqual(len(m['frames']),len(fs));self.assertEqual(json.loads((out/'audit.json').read_text())['status'],'PASS')
                self.assertEqual([e['frame'] for e in m['events']],[r['hit_frame'],r['follow_frame']])
                with Image.open(out/'attack-east.png') as sheet:self.assertEqual(sheet.size,(h.SIZE[0]*len(fs),h.SIZE[1]))
    def test_export_rejects_legacy_before_publishing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with self.assertRaises(ValueError):h.export('greatsword',out,h.LEGACY_POSES['greatsword'])
            self.assertFalse((out/'attack-east.png').exists())

if __name__=='__main__':unittest.main(verbosity=2)
