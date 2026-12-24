"""Laurel's throne route must preserve the earlier forest, party and battle outcome."""
import json
import unittest

from tools import laurel_palace as p


class LaurelPalace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.SOURCE.read_bytes() if p.SOURCE.exists() else p.laurel.build()
        cls.trial=p.build(cls.base)

    def test_only_the_reviewed_ranges(self):
        self.assertEqual(p.r.sha(self.trial),p.SHA)
        with self.assertRaisesRegex(ValueError,"Expected Laurel"):
            p.build(self.trial)
        scene=p.p.build(p.p.SOURCE.read_bytes())
        restored=bytearray(self.trial)
        for lo,hi in p.AREAS:
            self.assertEqual(restored[lo:hi],scene[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(p.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(self.trial[0x535000:0x536800],self.base[0x535000:0x536800])

    def test_control_and_trial_buttons(self):
        control,_,start=p.actions(False)
        trial,shots,newstart=p.actions(True)
        self.assertEqual((start,len(control)),(newstart,len(trial)))
        self.assertEqual(trial[:len(p.approach()[0])],p.approach()[0])
        self.assertEqual([i+p.a.FIRST for i,(a,b) in enumerate(zip(control,trial)) if a!=b],
                         list(range(64002,64007)))
        self.assertEqual(max(shots),p.END)
        self.assertEqual([trial[65362-p.a.FIRST+40*i] for i in range(10)],
                         [p.a.CORE.DOWN if i==4 else p.a.CORE.UP if i==8 else p.a.CORE.A for i in range(10)])

    @unittest.skipUnless((p.ROOT/"evidence/results.json").exists(),"Requires private throne recordings")
    def test_cold_and_supplemental_recordings(self):
        root=p.ROOT/"evidence"
        report=p.verify(root,self.base,self.trial)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text(),p.gallery(root,report))
        self.assertEqual((report["slots"],report["markers"],report["samples"]),(3072,1662,229379))
        run=report["campaign"]
        self.assertEqual(run["pixels"],[863,980,1506,1284,3314,3606,3698,4715,5369])
        self.assertEqual((run["boss"],run["field"],run["identical_wram"]),(6684,21052,12031))
        self.assertEqual(run["summary"],dict(frames=29,bytes=85,adjacent=82))
        self.assertEqual([d["at"] for d in report["boundaries"]],["22A0","2A25","2C09"])
        self.assertEqual([i[-1] for i in run["trial"]["waits"]],[t-p.EARLIER for t in p.p.TAPS])
        self.assertEqual(run["trial"]["live"],[63803,63933,64268,64616])
        run["differences"][0]["next"][0]^=1
        with self.assertRaisesRegex(ValueError,"Unexpected battle memory differences"):
            p.diagnose(run["differences"])
