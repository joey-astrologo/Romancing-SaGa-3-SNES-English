"""Enemy and party actions on Thomas's controller tape."""
from unittest import TestCase, skipUnless
from tools import basil_actions as b

private=(b.q.TIMED/"A"/"test.sfc").is_file()


class BasilActions(TestCase):
    def test_frames(self):
        self.assertEqual(len(b.FRAMES["thomas"]),7780)
        self.assertEqual(len(b.FRAMES["khalid"]),720)
        self.assertEqual(len(b.VISIBLE),136)
        for start in b.ACTIONS:
            first=b.INTERVALS[start]
            self.assertEqual({t for t,j in b.VISIBLE.items()if j==start},set(range(first,first+34)))
            self.assertTrue(set(range(start-6,first+36)).issubset(b.FRAMES["thomas"]))
        self.assertEqual(len(set(b.ACTIONS.values())),4)

    def test_geometry(self):
        for ptr,expected in ((0x34cc,(28,28)),(0x2860,(3,10)),(0x2cd4,(3,4))):
            label,width,_,_=b.INTERNAL[ptr]
            self.assertEqual(b.a.b.layout(label,width)[0],expected)
        self.assertEqual(len(b.centered()),128)
        data=b.centered()
        found=set()
        for x in range(32):
            for y in range(16):
                offset=y//8*64+x//8*16+y%8*2
                mask=1<<(7-x%8)
                if data[offset]&mask and not data[offset+1]&mask:
                    found.add((24+x,y))
        self.assertEqual(found,b.a.b.layout("Feint",80)[1])

    def test_joint(self):
        before,after=b.c.buttons(),b.joint_tape()
        self.assertEqual(len(before),len(after))
        self.assertEqual([t for t,(x,y)in enumerate(zip(before,after))if x!=y],
                         [113323,113324,113325,113347,113348,113349])
        synced=b.joint_tape("english")
        self.assertEqual([t for t,(x,y)in enumerate(zip(after,synced))if x!=y],
                         [113339,113340,113341])
        with self.assertRaisesRegex(ValueError,"Unknown"):
            b.joint_tape("other")

    @skipUnless(private,"requires private timed A")
    def test_composition(self):
        image=b.parent()
        self.assertEqual(b.r.sha(b.apply(image)),b.SHA)
        self.assertEqual(b.r.sha(b.apply(image,both=True)),b.BOTH)
        earlier=b.apply(image)
        for pc in (*b.PRIOR,0x19e162,0x19e16e):
            self.assertEqual(earlier[pc],image[pc])
        other={0x53,0x54,0x55,0x5d,0x65}
        for pc,data in b.edits(image,both=True):
            self.assertNotIn(pc>>16,other)
            self.assertNotIn((pc+len(data)-1)>>16,other)
        with self.assertRaises(ValueError):
            b.pair_images(image,b.apply(image,both=True))

    @skipUnless(private,"requires private timed A")
    def test_guards(self):
        image=bytearray(b.parent())
        for pc in (*b.PRIOR,0x5ed800,0x5edac0,0x1eda80,0x3a5810,0x3902aa,0x3d2cd4,0x3d34cc,
                   0x3d2860,0x26e540,0x1dffc0,0x2f2f40,0x19e15a):
            image[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                b.guard(image)
            image[pc]^=1
        image[0x506000:0x506003]=bytes.fromhex("80da5e")
        with self.assertRaisesRegex(ValueError,"reference"):
            b.guard(image)

    @skipUnless((b.ROOT/"results.json").is_file(),"requires private replay")
    def test_controller(self):
        import json
        actual=b.verify(b.ROOT,b.parent(),b.apply(b.parent()))
        self.assertEqual(actual,json.loads((b.ROOT/"results.json").read_text()))
        self.assertEqual(actual["thomas"]["temporary"],7454)
        self.assertEqual(actual["thomas"]["visible"],136)
        self.assertEqual(actual["khalid"]["temporary"],0)
        self.assertEqual(actual["mesen"]["match"],[8,0,-112])
        self.assertEqual(actual["mesen"]["bow"],[124,-4,-154])

    @skipUnless((b.ROOT/"cleanboth"/"legacy"/"defend"/"turn.tsv").is_file(),"requires alternate replay")
    def test_both(self):
        self.assertEqual(b.verify_alternate()["knee"],[0,112,14])
