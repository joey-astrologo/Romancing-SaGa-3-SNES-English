"""Forest acceptance boundary and recorded Snes9x follow-up outcomes."""
import unittest
from unittest.mock import patch
from PIL import Image
from tools import forest_outcome as o

p=o.pine_party
f=o.forest


class ForestSchedule(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(o.schedule(),128909)
        original=f.inputs
        with patch.object(f,"inputs",lambda t,end: None if t==10440 else original(t,end)):
            with self.assertRaisesRegex(ValueError,"schedule"):
                o.schedule()

    def test_consistent_shift(self):
        for deltas in ([0,0,None],[None,None],[0,-416,None],[-80,31]):
            o.check_shift(deltas)
        for frames in (-3,4):
            with self.assertRaisesRegex(ValueError,"Consistent"):
                o.check_shift([None,frames,frames])


@unittest.skipUnless((p.ROOT/"forest/7/image.sha256").exists() and (o.CONTROL/"7/image.sha256").exists(),
                     "Needs the recorded Pine party and forest comparisons")
class ForestEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=(p.ROOT/"test.sfc").read_bytes()
        cls.old=o.record(o.CONTROL/"3",f.BASE,3)
        cls.new=o.record(p.ROOT/"forest/3",p.SHA,3)

    def test_report(self):
        data=o.verify(p.ROOT,self.image)
        self.assertEqual((data["screen_pairs"],data["frames"],data["different_roaming"]),(104,54517,3))
        cases=data["items"]
        self.assertEqual([item["item"] for item in cases if item["roaming"] is not None],[0,3,7])
        self.assertFalse(any(item["return_delta"] for item in cases))
        self.assertIsNone(cases[3]["control"]["load"])
        self.assertEqual(cases[3]["trial"],dict(transition=14962,load=14990,hp=[74,74,88,110]))
        self.assertEqual(cases[7]["next_delta"],-416)
        self.assertEqual(cases[7]["trial"]["hp"],cases[7]["control"]["hp"])

    def test_no_manufactured_state_changes(self):
        # Panacea has a new later encounter. Even on this route, the
        # approved exception must never mask inventory, input or damage.
        for name,t,offset in (("damage",12135,0x514),("counter",13400,0xad0),
                              ("early timer",13500,0x30d),("return",13517,0xad2),
                              ("command",14500,0xa80),("RNG before second load",14900,0xad0),
                              ("changed timer",14770,0x30d),("next slot",14990,0x847),
                              ("event",15000,0xad2),("movement",15500,0xad4),
                              ("equipment",15500,0x47),("bag",15600,0x32a)):
            data=bytearray(self.new)
            data[(t-f.FIRST)*f.STRIDE+offset]^=1
            with self.subTest(name=name),self.assertRaises(ValueError):
                o.compare(self.old,data,3)

    def test_party_digits_and_neighbors(self):
        images=[Image.open(d/"bag.png").convert("RGB") for d in (o.CONTROL/"3",p.ROOT/"forest/3")]
        state=f.sample(self.new,f.EVENTS[3][2]+932,0,1280)
        o.roster(*images,state)
        for pt in ((12,100),(132,43),(237,206),(480,34)):
            changed=images[1].copy()
            changed.putpixel(pt,(0,0,0) if changed.getpixel(pt)==(8,8,8) else (8,8,8))
            with self.assertRaises(ValueError):
                o.roster(images[0],changed,state)

    @unittest.skipUnless((f.packet.ROOT/"test.sfc").exists(),"Needs private build inputs")
    def test_image_guards(self):
        o.check_image(self.image,p.SHA)
        for pc in (0x1aa,0x2dd82,0x3d0000):
            bad=bytearray(self.image)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                o.check_image(bad,o.r.sha(bad))
            if pc<0x50000:
                with self.assertRaisesRegex(ValueError,"RNG bank"):
                    o.check_image(bad,o.r.sha(bad),extra_edits=[(pc,bad[pc:pc+1])])

    @unittest.skipUnless((f.ROOT/"follow/trial/4/image.sha256").exists(),"Needs historical Cypress captures")
    def test_specific_early_return(self):
        a=o.record(o.CONTROL/"4",f.BASE,4)
        b=o.record(f.ROOT/"follow/trial/4",f.SHA,4)
        with self.assertRaisesRegex(ValueError,"first fight"):
            o.compare(a,b,4)
        self.assertEqual(o.compare(a,b,4,allow_early_return=True)["return_delta"],-1)
        with self.assertRaisesRegex(ValueError,"first fight"):
            o.compare(a,bytes([b[0]^1])+b[1:],4,allow_early_return=True)
