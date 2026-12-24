"""Inspect both tables independently and replay the item target transitions."""
import unittest
from tools import party_digits as p


class PartyDigits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.ROM.read_bytes()
        cls.image=p.build(cls.base)
        cls.report=p.verify(p.ROOT,cls.base,cls.image)

    def test_digit_shapes_and_spacing(self):
        def ink(buf):
            return {(x,y) for x in range(len(buf)//2) for y in range(8)
                    if buf[16*(x//8)+2*y] & (1<<(7-x%8))}
        glyphs=[ink(self.base[pos:pos+32]) for pos in range(p.GLYPHS,p.GLYPHS+320,32)]
        self.assertEqual(len(set(map(frozenset,glyphs))),10)
        for start,count in ((0x5f0000,1000),(0x5e8000,128)):
            for value in range(count):
                tile=self.image[start+64*value:start+64*(value+1)]
                self.assertEqual(tile[1::2],bytes(32))
                self.assertEqual(ink(tile),{(x-4+j*10,y) for j,c in enumerate(str(value))
                                            for x,y in glyphs[int(c)]},value)

    def test_source_and_limits(self):
        self.assertEqual(p.r.sha(self.image),p.SHA)
        with self.assertRaises(ValueError):
            p.build(self.image)
        for n in (-1,1000):
            with self.assertRaises(ValueError):
                p.tiles(self.base,n)

    def test_frames_and_party(self):
        self.assertEqual(self.report['frames'],10564)
        self.assertEqual(self.report['snapshots'],316)
        self.assertEqual(self.report['screen_pairs'],16)

    def test_healing(self):
        data=self.report["transfers"]
        self.assertEqual(data['bytes'],19*64)
        self.assertEqual(sorted(set(data["values"])),list(range(1,11)))
        self.assertEqual((data["first"],data["last"]),(236,259))
