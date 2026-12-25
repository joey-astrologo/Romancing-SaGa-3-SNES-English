"""Exercise the existing Spruce and additional Dogwood enemy-name routes."""
from unittest import TestCase,skipUnless
from tools import dogwood_faye as f


def target(image,actor,origin=0x0a0b,cells=4,source=0x1200,bank=0xfd):
    """Step only the assembled dispatch up to one of the four renderers."""
    pc=0xffecb6
    y=zero=None
    for _ in range(40):
        if pc in (0xffecc0,0x5e6c37,0xed5ee5,0xfe9fb9):
            return pc
        pos=pc-0xc00000 if pc>=0xc00000 else pc
        op=image[pos]
        if op==0x5c:
            pc=int.from_bytes(image[pos+1:pos+4],"little")
        elif op in (0xe0,0xc0):
            zero=(source if op==0xe0 else y)==int.from_bytes(image[pos+1:pos+3],"little")
            pc+=3
        elif op in (0xd0,0xf0):
            pc+=2
            if zero==(op==0xf0):
                pc+=int.from_bytes(image[pos+1:pos+2],"little",signed=True)
        elif op==0xa4:
            y={0x9e:actor,0x7e:origin,0x80:cells}[image[pos+1]]
            pc+=2
        elif op==0xc9:
            zero=bank==image[pos+1]
            pc+=2
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Unbounded name dispatch")


@skipUnless((f.ROOT/"control/test.sfc").exists(),"requires private Dogwood pair")
class ThirdName(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=(f.ROOT/"control/test.sfc").read_bytes()
        cls.image=f.apply(cls.base)

    def test_overlay(self):
        self.assertEqual(f.r.sha(self.image),f.SHA)
        self.assertEqual([(p,len(raw))for p,raw in f.edits(self.base)],[(0x3fecdf,1),(0x3fecf6,4),(0x5e6c20,96)])
        with self.assertRaisesRegex(ValueError,"Wrong Faye parent"):
            f.apply(self.image)

    def test_all_actor_ids(self):
        for actor in range(65536):
            self.assertEqual(target(self.image,actor),0x5e6c37 if actor==0x15b5 else 0xffecc0)
            self.assertEqual(target(self.image,actor,0x190b),0xed5ee5 if actor==0x15a6 else 0xffecc0)

    def test_native_fallback(self):
        for kind,values,correct in (("source",range(65536),0x1200),("origin",range(65536),0xa0b),
                                    ("bank",range(256),0xfd),("cells",range(256),4)):
            for val in values:
                if val!=correct:
                    self.assertEqual(target(self.image,0x15b5,**{kind:val}),target(self.base,0x15b5,**{kind:val}))

    @skipUnless((f.ROOT/"f1065/defend/actor.tsv").exists(),"requires Mesen and Snes9x recordings")
    def test_visual_and_timing(self):
        data=f.verify()
        self.assertEqual(data["mesen"],dict(samples=2800,clocks=202326,delta=0))
        self.assertEqual(sum(row["frames"]for row in data["rows"]),20276)
        self.assertTrue(all(row["margins"]==[17,17]for row in data["rows"]))
