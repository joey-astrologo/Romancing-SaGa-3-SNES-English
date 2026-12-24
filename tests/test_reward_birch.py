"""Exercise overlapping Willow spans and the three partial strip substitutions."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import reward_birch as b, reward_willow as w, roster, willow_build


class BirchRewards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = willow_build.build()
        cls.base = cls.parent[1]
        cls.edits = b.edits(cls.base)
        cls.image = b.apply(cls.base)

    def test_guarded_composition(self):
        self.assertEqual(b.r.sha(self.image),"cf826a3d895f74f1352c55da6f3b18229db4dc19b63740733b02ac2a9014f307")
        self.assertEqual(self.image,roster.combine(self.parent,self.edits,replacements=b.REPLACEMENTS)[1])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))
        self.assertTrue(all(a+len(data)<=z for (a,data),(z,_) in zip(self.edits,self.edits[1:])))
        self.assertEqual(sum(len(data) for p,data in self.edits if p not in b.REPLACEMENTS),517)
        self.assertEqual(self.image[0x2CDC2:0x2CF4F],self.base[0x2CDC2:0x2CF4F])
        self.assertEqual(self.image[0x2FDEF8:0x2FDEFD],bytes.fromhex("50 60 80 A0 C0"))

    def test_refuses_changed_input(self):
        for pos in (*b.SOURCES,*b.MASKS,*(p for p,_,_ in b.ROUTINES),*(p for p,_ in self.edits)):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                changed = bytearray(self.base)
                changed[pos] ^= 1
                b.edits(changed)

    def test_partial_replacements_decode_to_full_labels(self):
        # The assembler copies only these fragments into the existing Willow strips.
        rows = list(map(bytearray,w.strips()))
        for i,pos,start,n in ((0,0x2F2862,32,32),(1,0x2F2882,32,32),
                              (4,0x2E3700,16,80),(5,0x2F1B85,16,80),
                              (6,0x2A4DEB,64,96),(7,0x2A5373,64,96)):
            rows[i][start:start+n] = self.image[pos:pos+n]
        self.assertEqual(tuple(rows),b.strips())
        for i,text,left,span in ((0,b.GAIN,21,120),(4,b.ITEM,15,80),(6,b.GOLD,2,80)):
            points,_ = b.latin.compose(text,b.batch.FONT)
            ink = {(x+left,y) for x,y in points}
            edge = {(x+u,y+v) for x,y in ink for u,v in ((1,0),(-1,0),(0,1),(0,-1))}
            self.assertTrue(all(0<=x<span and 0<=y<16 for x,y in edge))
            for y in range(16):
                row = rows[i+y//8]
                for x in range(span):
                    pos = (16 if i==4 else 0)+16*(x//8)+2*(y%8)
                    value = sum(((row[pos+k]>>(7-x%8))&1)<<k for k in (0,1))
                    expected = 1 if (x,y) in ink else 2 if i==0 else 3 if (x,y) in edge else 2*((x+y)&1)
                    self.assertEqual(value,expected)

    def test_transfer_detects_neighbor_or_digit_damage(self):
        masks = b.strips()
        for kind in ("gain","item","gold"):
            with self.subTest(kind=kind),TemporaryDirectory() as tmp:
                d = Path(tmp)
                name = "gain" if kind=="gain" else "reward"
                data = bytearray(bytes(range(256))*(8 if kind=="item" else 4))
                (d/(name+"-before.bin")).write_bytes(data)
                positions = w.placements(kind,1)
                for pos,i in positions:
                    data[pos:pos+len(masks[i])] = masks[i]
                path = d/(name+"-after.bin")
                path.write_bytes(data)
                b.verify_transfer(d,d,kind)
                for pos,i in positions:
                    for k in (pos-1,pos,pos+len(masks[i])):
                        changed = data.copy()
                        changed[k] ^= 1
                        path.write_bytes(changed)
                        with self.assertRaises(ValueError):
                            b.verify_transfer(d,d,kind)
