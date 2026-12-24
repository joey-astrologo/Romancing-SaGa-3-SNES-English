"""Guard compact victory amounts, shared Bold masks and neighboring pixels."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools import birch_build, reward_aspen as a, roster


class AspenRewards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = birch_build.build()
        cls.base = cls.parent[1]
        cls.image = a.apply(cls.base)

    def test_guarded_composition(self):
        spans = a.edits(self.base)
        self.assertEqual(a.r.sha(self.image),"15d03b9c86dfd254a47c62da98b0e7f2a81caafc767e34f03e254b79fc300de8")
        self.assertEqual(roster.combine(self.parent,spans,replacements=a.REPLACEMENTS)[1],self.image)
        self.assertEqual(self.image[0x2CF11:0x2CF70],self.base[0x2CF11:0x2CF70])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))
        self.assertEqual(sum(len(row) for p,row in spans if p not in a.REPLACEMENTS),213)
        self.assertTrue(all(p+len(row)<=q for (p,row),(q,_) in zip(spans,spans[1:])))
        # The checkerboard clear must end exactly at the right border.
        self.assertEqual([0x40+2*n for n in self.image[0x2FDEF0:0x2FDEF5]],
                         [0x180,0x1A0,0x1C0,0x1D0,0x1F0])

    def test_battle_list_terminator(self):
        # C2:A89B reads every other byte until the first FF, even though
        # the terminator also looks like the start of an unused FF run.
        self.assertEqual(self.image[0x2A89B:0x2A8A3],bytes.fromhex("bf 4b 39 fe c9 ff f0 10"))
        self.assertEqual(self.image[0x3E394B:0x3E39AE],self.base[0x3E394B:0x3E39AE])
        self.assertEqual(self.image[0x3E394B:0x3E3A4B:2].index(255),49)
        self.assertEqual(self.image[0x3FF760],255)
        self.assertEqual(self.image[0x2FDEA2:0x2FDEA6],bytes.fromhex("22 61 f7 ff"))

    def test_bad_sources_and_overlap(self):
        for p in (0x2CF4B,0x3D9AA4,0x2DDB00,0x2DDD7F,0x16A660,0x3EEF5F,0x2A4DEB,0x2A5373,
                  *(pos for pos,_,_ in a.w.ROUTINES),*(pos for pos,_ in a.edits(self.base))):
            with self.subTest(pos=hex(p)),self.assertRaises(ValueError):
                changed = bytearray(self.base)
                changed[p] ^= 1
                a.edits(changed)
        for amount in (0,-1,100000,"76",1.5,True):
            with self.assertRaises(ValueError):
                a.layout(amount)

    def test_merged_digit_masks(self):
        # Every pair at all four possible boundaries. Decode the actual mask
        # words and table, independent of the Python font drawing routine.
        for n in range(2,6):
            for digits in range(100):
                text = f"{digits:02d}"+"0"*(n-2)
                rows = [bytearray(bytes.fromhex("005500aa")*(4*n)) for _ in range(2)]
                for i in reversed(range(n)):
                    index = self.image[0x3FF7E1+int(text[i])]
                    for y in range(16):
                        mask,ink = struct.unpack_from("<HH",self.image,0x2DDB00+64*index+4*y)
                        row = rows[y//8]
                        for tile,shift in ((i,8),(i+1,0)):
                            if tile>=n:
                                continue
                            k = tile*16+2*(y%8)
                            outline = (mask>>(shift+n-i-1))&255
                            fill = (ink>>(shift+n-i-1))&255
                            row[k] |= outline
                            row[k+1] = (row[k+1]|outline)^fill
                self.assertEqual(tuple(rows),a.w.text_strips(text,n*8,n-1,speech=False),text)

    def test_payment_bounds_and_grammar(self):
        self.assertEqual(set("".join(map(str,a.AMOUNTS))),set("0123456789"))
        for amount in a.AMOUNTS:
            with self.subTest(amount=amount),TemporaryDirectory() as tmp:
                d = Path(tmp)
                text,left,suffix,offset = a.layout(amount)
                self.assertEqual(suffix,"aurum gained." if amount==1 else "aurums gained.")
                self.assertEqual(offset+2-(left+a.batch.width(text)),2)
                strips = a.w.text_strips(text,offset,left,speech=False)
                labels = a.w.text_strips(suffix,80,2,speech=False)
                data = bytearray(bytes(range(256))*4)
                (d/"reward-before.bin").write_bytes(data)
                for i,start in enumerate((64,576)):
                    data[start:start+2*offset+160] = strips[i]+labels[i]
                path = d/"reward-after.bin"
                path.write_bytes(data)
                a.verify_transfer(d,d,amount)
                for k in (63,64,64+offset*2,575,576,576+offset*2+160):
                    wrong = data.copy()
                    wrong[k] ^= 1
                    path.write_bytes(wrong)
                    with self.assertRaises(ValueError):
                        a.verify_transfer(d,d,amount)
