"""Check the low-item fallback and the independently timed skill panels."""
from unittest import TestCase,skipUnless
from tools import thyme_aligned as v,thyme_julian as j

q,t=v.q,v.t


class Aligned(TestCase):
    def test_delays(self):
        self.assertEqual([original-current for original,current in zip(q.PARAMS,v.PARAMS)],[56,56,56,56,0])

    @skipUnless(q.SRC.exists(),"requires private Basil")
    def test_branch(self):
        img=q.parent()
        blocks=dict(v.edits(img))
        self.assertNotIn(0x3a5e1c,blocks)
        self.assertEqual(blocks[0x3a5e65],bytes.fromhex("6128"))
        trial=v.apply(img)
        self.assertEqual(v.r.sha(trial),v.ONLY)
        # Every low X reaches the previous comparison, and all five
        # title sources exceed the new cutoff.
        pc=0x3a5e64
        self.assertEqual(trial[pc:pc+5],bytes.fromhex("e0612890ad"))
        dest=pc+5+int.from_bytes(trial[pc+4:pc+5],"little",signed=True)
        self.assertEqual(dest,0x3a5e16)
        self.assertEqual(trial[dest:dest+10],img[dest:dest+10])
        self.assertEqual(trial[0x5e62d0:0x5e62df],img[0x5e62d0:0x5e62df])
        threshold=int.from_bytes(trial[pc+1:pc+3],"little")
        self.assertTrue(all(src<threshold for src in (0x288,0x2b0,0x2860)))
        self.assertTrue(all(threshold<=row[0]<0x2ce9 for row in q.META.values()))
        self.assertEqual(q.apply(img)[0x5ee000:0x5ee9e0],trial[0x5ee000:0x5ee9e0])
        with self.assertRaises(ValueError):
            v.edits(trial)

    @skipUnless((t.ALIGNED/"combat/results.json").exists(),"requires aligned Thyme")
    def test_pair(self):
        import json
        root=t.ALIGNED/"combat"
        control=(t.ALIGNED/"no_battle.sfc").read_bytes()
        trial=t.read(t.ALIGNED)
        self.assertEqual(v.apply(control),trial)
        with self.assertRaises(ValueError):
            v.pair_images(control,t.read())
        result=v.verify(root,control,trial)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual(result["mesen"]["reject"],[552,876])
        self.assertEqual(result["mesen"]["knee"],[0,0])
        self.assertEqual(sum(result[k]["visible"]for k in q.TURNS),170)

    @skipUnless((t.ALIGNED/"combat/lighting/trial/sha256.txt").exists(),"requires aligned Julian")
    def test_lights(self):
        before=t.b.FINAL/"routes/julian"
        after=t.ALIGNED/"routes/julian"
        self.assertEqual(j.compare(before,after,"states.z"),
                         dict(frames=25300,bytes=0,video=25301,light=[22175,22235,22355],pixels=[42,42,21]))
        with self.assertRaises(ValueError):
            j.compare(t.FINAL/"routes/julian",after,"states.z")
