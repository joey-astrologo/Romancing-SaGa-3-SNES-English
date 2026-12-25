"""Validate the battle overlay on Hemlock independently of the Myules scenes."""
from unittest import TestCase,skipUnless
from tools import hemlock_actions as h


class HemlockActions(TestCase):
    def test_wrong_cartridge(self):
        with self.assertRaisesRegex(ValueError,"Wrong Hemlock"):
            h.controls(bytes(0x800000))

    @skipUnless((h.ROOT.parent/"test.sfc").exists(),"requires Hemlock trial")
    def test_control_images(self):
        image=(h.ROOT.parent/"test.sfc").read_bytes()
        original,dart=h.controls(image)
        self.assertEqual(h.r.sha(original),"5df6a0d836832ab6d6487b94d39d09f05cf4a94533db4155f4f4040141cd49fd")
        self.assertEqual(h.r.sha(dart),"63d23b08c720b204a2185d208130b828417d4b1ebc35ddd80c46a69a7bc4b127")
        self.assertEqual(image[0x5e6c80:0x5e6ea0],original[0x5e6c80:0x5e6ea0])
        self.assertEqual(image[0x5e6c20:0x5e6c80],dart[0x5e6c20:0x5e6c80])

    @skipUnless((h.ROOT/"results.json").exists(),"requires completed Hemlock recordings")
    def test_screens_states_and_timing(self):
        v=h.verify(h.ROOT,(h.ROOT.parent/"test.sfc").read_bytes())
        self.assertEqual(v,dict(candidate=h.SHA,
            sylvan=dict(frames=54517,snapshots=40,actions=18,margins=[14,15],
                        mesen=dict(samples=2800,sylvan=-2,feint=0,native=0)),
            faye=dict(frames=20276,snapshots=15,cases=3,margins=[17,17],
                      mesen=dict(samples=2800,clocks=202326,delta=0)),
            monika=dict(frames=35900,shots=37)))
