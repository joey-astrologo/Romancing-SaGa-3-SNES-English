"""Guard the level-up renderer, its shared source and the letter shifts."""
import struct
import unittest

from tools import aspen_build, gain_linden as g, roster, storage


class LindenGains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = aspen_build.build()
        cls.base = cls.parent[1]
        cls.image = g.apply(cls.base)
        cls.edits = g.edits(cls.base)

    def test_boundaries(self):
        self.assertEqual(g.r.sha(self.image),"d2347a221179fd403bfe99d56c79a2206c33901aea5bcd64448b7365f5da7d19")
        self.assertEqual(self.image,roster.combine(self.parent,self.edits)[1])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))
        self.assertTrue(all(p+len(row)<=q for (p,row),(q,_) in zip(self.edits,self.edits[1:])))
        self.assertEqual(sum(len(row) for p,row in self.edits if p!=0x2CE3B),571)
        self.assertEqual(self.image[0x2CE3B:0x2CE3F],bytes.fromhex("22 0d ff c0"))
        self.assertEqual(self.image[0x2CD7A:0x2CE3B],self.base[0x2CD7A:0x2CE3B])
        self.assertEqual(self.image[0xFFB0:0xFFDC],self.base[0xFFB0:0xFFDC])
        for start,end in storage.BATTLE_TABLES:
            self.assertEqual(self.image[start:end],self.base[start:end])
        for pos in (0x3DED90,0x3A5F92):
            self.assertEqual(self.image[pos],255)

    def test_guards(self):
        for pos in (0x3D9808,0x3A5A80,0x2DD000,*(p for p,_,_ in g.SOURCES),*(p for p,_ in self.edits)):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                changed = bytearray(self.base)
                changed[pos] ^= 1
                g.edits(changed)
        with self.assertRaises(ValueError):
            g.layout("11")

    def test_graphic_reconstruction(self):
        # Read the real encoded text and widths. Reconstruct both tile planes
        # and check that no neighbor, including the border, needs to change.
        shifts = set()
        for i in range(11):
            text,offset,span,_ = g.layout(str(i))
            col,cells,pen,index = struct.unpack_from("<BBBB",self.image,0xFF84+4*i)
            self.assertEqual((col,offset,span),g.GEOMETRY[cells])
            self.assertEqual(cells,g.CELLS[i])
            left = (span-g.batch.width(text))//2
            self.assertEqual(pen,offset//2+left)
            addr = (0x3DED91 if index<128 else 0x3A5F93)+(index%128)
            encoded = self.image[addr:self.image.index(255,addr)]
            self.assertEqual(encoded,bytes(g.batch.CODES[c] for c in text))
            rows = [bytearray(bytes([0,255])*span) for _ in range(2)]
            for code in encoded:
                shift = pen%8
                shifts.add(shift)
                for y in range(1,15):
                    mask = struct.unpack_from("<H",self.image,0x2DD002+code*64+4*y)[0]>>shift
                    for tile,ink in ((0,mask>>8),(1,mask&255)):
                        pos = 16*(pen//8+tile)+2*(y%8)-offset
                        self.assertTrue(0<=pos<len(rows[y//8])-1)
                        rows[y//8][pos] ^= ink
                        rows[y//8][pos+1] ^= ink
                pen += self.image[0x3A5A80+code]
            self.assertEqual(tuple(rows),g.reward_willow.text_strips(text,span,left,speech=True))
        self.assertEqual(shifts,set(range(8)))
        self.assertEqual(g.layout("mp")[:3],("MP Increased!",0xE0,120))

    def test_usage_bits_and_capped_competitors(self):
        # The case-specific verifier should reject an otherwise plausible
        # actor snapshot if the renderer was shown a fabricated increase.
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            actor = bytearray(128)
            actor[0],actor[0x35] = 7,0x80
            (folder/"original.bin").write_bytes(actor)
            actor[0x25],actor[0x1B],actor[0x1D] = 1,250,250
            (folder/"setup.bin").write_bytes(actor)
            (folder/"rates.bin").write_bytes(bytes([100])+bytes(16))
            (folder/"end.bin").write_bytes(actor+bytes(0x46A-128))
            with self.assertRaisesRegex(ValueError,"committed gain"):
                g.verify_event(folder,"0")
            with self.assertRaisesRegex(ValueError,"usage setup"):
                g.verify_event(folder,"1")
