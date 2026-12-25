"""Thomas notices, live timing, unavailable branches and the remaining panel widths."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from tools import rosemary_battle as b, rosemary_battle_guard as guard, rosemary_battle_review as review


def changed(image,addr):
    out=bytearray(image)
    out[addr]^=1
    return bytes(out)


class RosemaryBattle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.parent.read()
        cls.trial=b.apply(cls.base)
        cls.guarded=guard.guarded(cls.trial)

    def test_footprint(self):
        self.assertEqual(b.r.sha(self.trial),b.SHA)
        self.assertEqual(b.r.sha(self.guarded),guard.SHA)
        self.assertEqual(guard.apply(self.base),self.guarded)
        self.assertEqual([(hex(k),len(v))for k,v in b.recipe(self.base)],[
            ('0x20c23',4),('0x2cd9b',3),('0x2cee6',4),('0x2ffce',20),('0x61c200',175),
            ('0x61c800',416),('0x61d680',174),('0x61d830',127),('0x61db00',544),('0x61de40',704)])
        self.assertEqual(self.base[0x2ff6e:0x2ffce],self.trial[0x2ff6e:0x2ffce])
        self.assertEqual(self.base[0x2ffe2:0x30000],self.trial[0x2ffe2:0x30000])
        self.assertEqual(self.guarded[guard.START:guard.START+22],
                         b.h('0848a546c929f00668285c70ded8a565c913d0f46828'))

    def test_changed_sources(self):
        for addr in (0x2cd9b,0x2ff6e,0x2ffce,0x17e5f1,0x370ac4,0x61d830,0x21c800):
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                b.edits(changed(self.base,addr))
        for addr in (guard.START,0x61d8af,0x21d8bc,0x3e00a6,0x3ee415,0x26625,0x2e09c):
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                guard.guarded(changed(self.trial,addr))
        with self.assertRaises(ValueError):
            guard.guarded(self.trial[:0x10000]+b.h('afd861')+self.trial[0x10003:])
        with self.assertRaises(ValueError):
            guard.guarded(self.guarded)

    def test_weapon_flags(self):
        actual=guard.sources(self.base)
        self.assertNotIn(41,actual)
        self.assertEqual(sorted(actual),[13,15,18,36,37,45,46])

    def test_other_notices(self):
        self.assertEqual(review.widths(),{326:(77,75,120,(75,)),330:(119,151,136,(98,50)),331:(44,76,96,(23,50))})

    def test_envelopes(self):
        self.assertEqual((len(b.VIDEO),len(b.MEMORY),len(b.PNG)),(604,743,10))
        self.assertEqual([b.VIDEO[t] for t in sorted(b.PNG)],
                         ['top','bottom','formation','top','bottom','item','formation','bottom','bottom','formation'])
        self.assertTrue(set(b.VIDEO)<=set(b.MEMORY)<=set(b.frames.STEPS))
        self.assertFalse(set(b.frames.LEGACY)&set(b.MEMORY))

    def check_report(self,report,root,sha):
        self.assertEqual(report['trial'],sha)
        self.assertEqual(tuple(report[k]for k in ('field','battle','video','cpu','visible','memory','notices','legacy')),
                         (137415,129416,2519,63,604,743,10,7))
        self.assertEqual((root/'index.html').read_text().count('data:image/png;base64,'),20)

    @unittest.skipUnless((b.PROOF/'results.json').exists(),'Requires the Thomas replay')
    def test_ordinary(self):
        self.check_report(b.standalone(),b.PROOF,b.SHA)
        with TemporaryDirectory()as folder:
            self.assertEqual(review.gallery(Path(folder)),review.widths())

    @unittest.skipUnless((guard.ROOT/'results.json').exists(),'Requires both Thomas replays')
    def test_guarded(self):
        self.check_report(guard.standalone(),guard.ROOT,guard.SHA)

    @unittest.skipUnless((b.PROOF/'control'/'cpu61131.bin').exists() and
                         (b.r.CORES/'snes9x_libretro.dylib').exists(),'Requires Thomas checkpoint and local core')
    def test_assisted(self):
        with TemporaryDirectory()as folder:
            shots=guard.assisted(Path(folder))
        self.assertEqual(shots['guard'],shots['control'])
        self.assertNotEqual(shots['guard'],shots['trial'])
