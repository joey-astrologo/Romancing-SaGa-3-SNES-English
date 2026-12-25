"""Archive match, position checks and fresh captures for the two Archanoid skills."""
from unittest import TestCase, skipUnless
from tools import saffron_actions as q, saffron_bite as spacing


class SaffronActions(TestCase):
    def test_geometry(self):
        self.assertEqual(q.a.b.layout("Spiderweb",120)[0],(35,35))
        self.assertEqual(q.a.b.layout("Bite",32)[0],(3,10))
        self.assertEqual(len(q.a.pack("Spiderweb",120,(35,35))),512)
        self.assertEqual([len(row)for row in q.a.b.birch.strips("Bite",32)],[80,80])
        self.assertEqual({q.ACTOR[t]for t in q.WEB},{0x1597,0x15a6})
        self.assertEqual({q.ACTOR[t]for t in set(q.ACTOR)-q.WEB},{0x15a6,0x15b5})
        self.assertEqual((len(q.WEB),len(q.ACTOR)),(3,8))

    def test_positions(self):
        for key in ("thomas","khalid"):
            for turn in q.TURNS[key]:
                self.assertTrue(set(range(turn-6,turn+41)).issubset(q.FRAMES[key]))
        self.assertEqual(q.PROBES["match"][3],(-56,-50,0))
        self.assertEqual(q.PROBES["edge"][3],(0,0,798))
        self.assertEqual(q.PROBES["reject"][3],(158,0,774))

    @skipUnless((q.anise.ROOT/"no-roster.sfc").is_file(),"needs private Anise")
    def test_composition(self):
        base=q.parent()
        image=q.apply(base)
        self.assertEqual(q.r.sha(image),q.SHA)
        self.assertEqual(q._pair(base,image),(base,image))
        self.assertEqual(image[0x19bfb0:0x19bfba],base[0x19bfb0:0x19bfba])
        self.assertEqual(image[0x5e4200:0x5e4700],base[0x5e4200:0x5e4700])
        for pc in spacing.OFFSETS:
            self.assertEqual(base[pc:pc+80],image[pc:pc+80])
        alternate=spacing.centered(image)
        self.assertEqual(q.r.sha(alternate),spacing.SHA)
        for pc in spacing.OFFSETS:
            self.assertNotEqual(image[pc:pc+64],alternate[pc:pc+64])
            self.assertEqual(image[pc+64:pc+80],alternate[pc+64:pc+80])
        with self.assertRaises(ValueError):
            q._pair(base,alternate)

    @skipUnless((q.anise.ROOT/"no-roster.sfc").is_file(),"needs private Anise")
    def test_rejection(self):
        base=bytearray(q.parent())
        for p in (0x3d3260,0x3d3738,0x5ea16f,0x1ea16f,0x1ed710,0x5ed710,0x196cb0,0x23fab0,0x3a5e42,0x19bfba):
            with self.subTest(offset=p),self.assertRaises(ValueError):
                base[p]^=1
                q.guard(base)
            base[p]^=1
        base[0x550000:0x550003]=bytes.fromhex("00d35e")
        with self.assertRaisesRegex(ValueError,"reference"):
            q.guard(base)

    @skipUnless((q.ROOT/"index.html").is_file(),"needs private controller evidence")
    def test_evidence(self):
        base=q.parent()
        result=q.verify(q.ROOT,base,q.apply(base))
        self.assertEqual(result["thomas"]["visible"],102)
        self.assertEqual(result["khalid"]["visible"],136)
        self.assertEqual(result["monika"]["combat"],29000)
        self.assertEqual(sum(result[k]["labels"]for k in q.TURNS),8)
        self.assertEqual(result["mesen"]["edge"],(0,0,798))
