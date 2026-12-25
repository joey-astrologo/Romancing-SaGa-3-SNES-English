import string
import unittest

from tools import oregano_menu_phase as p


class ArmyPhase(unittest.TestCase):
    def test_alphabet(self):
        self.assertEqual(set(''.join(p.NAMES)),set(string.ascii_letters))
        self.assertEqual(set(map(len,p.NAMES)),set(range(1,9)))
        self.assertEqual(len(p.COMBOS),34)
        self.assertEqual(set(p.OTHER),set(p.v.POOL)-{32,42})

    def test_mask_table(self):
        masks,addresses,advances,tail=p.atlas()
        self.assertLessEqual(p.MASK+len(masks),p.END)
        self.assertEqual(masks[:28],bytes(28))
        self.assertEqual(advances[160:162],bytes(2))
        for letter,code in p.e.CODES.items():
            ink,width=p.m.latin.letter(letter,p.m.batch.FONT)
            self.assertEqual(advances[2*code:2*code+2],p.word(width*28))
            addr=int.from_bytes(addresses[2*code:2*code+2],'little')-p.MASK
            for shift in range(-7,14):
                off=addr+28*shift
                points={(x,y)for y in range(1,15)for x in range(16)
                        if masks[off+2*(y-1)+int(x<8)]&(128>>(x%8))}
                self.assertEqual(points,{(x+shift,y)for x,y in ink if 0<=x+shift<14})
        self.assertEqual(tail+11*28,p.MASK+len(masks))

    def test_budget(self):
        self.assertEqual(len(p.DELTA),8)
        ops,dispatch=p.code(p.atlas()[3],1200,740,p.DELTA)
        self.assertLess(len(ops)+p.ENTRY,p.ADV)
        self.assertEqual(len(dispatch),16)
        with self.assertRaises(ValueError):
            p.delay(2)
        with self.assertRaises(ValueError):
            p.apply(b'wrong candidate')

    @unittest.skipUnless((p.ROOT/'candidate/samples.tsv').exists(),'Local Snes9x army evidence')
    def test_arms(self):
        self.assertEqual(p.verify(),dict(sha=p.SHA,assisted=8430,phase=2380,fallback=4122,luna=54318,default=51630))
