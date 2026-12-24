"""Summit reader compatibility, spear and bow skills and exact Bold masks."""
from collections import Counter
import struct
import unittest

from tools import summit_build, tech_heading, tech_next as t


class SpearAndBowSkills(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tech_heading.apply(summit_build.build()[1])
        cls.image = t.apply(cls.base)

    def test_guarded_reader_extension(self):
        self.assertEqual(t.r.sha(self.image),"d0072c9066caa0150cf4421e8217893a52612f080fd40a275aa806c8cd18e23f")
        spans = t.edits(self.base)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(len(dict(spans)[0x2BF48D]),64)
        self.assertEqual(self.image[0x2BF48D:0x2BF490],bytes.fromhex("4c 74 07"))
        self.assertEqual(self.image[0x2BF490:0x2BF4CD],self.base[0x2BF490:0x2BF4CD])
        self.assertEqual(self.image[0x2BF500:0x2C0000],self.base[0x2BF500:0x2C0000])
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_decode_packed_masks(self):
        expected = {ptr:(count,text) for k,ptr,count,text in t.entries(self.base)}
        self.assertEqual(len(expected),84)
        masks = {}
        for addr in range(t.TABLE,t.TABLE+672,8):
            ptr,count,low,bank,columns,height = struct.unpack_from("<HBHBBB",self.image,addr)
            n,text = expected.pop(ptr)
            self.assertEqual(n,count)
            self.assertEqual(ptr<0x6000,addr<t.TABLE+35*8)
            pos = (bank-0xC0)*65536+low
            self.assertTrue(any(a<=pos and pos+columns*height<=a+size for a,size in t.AREAS))
            self.assertEqual(masks.setdefault(text,pos),pos)
            pixels = {(x+1,y+1) for x in range(columns*8) for y in range(height)
                      if self.image[pos+(x//8)*height+y]&(128>>(x%8))}
            want,width = t.latin.compose(text,t.batch.FONT)
            self.assertEqual(want,pixels)
            self.assertLessEqual(width,16*n)
        self.assertFalse(expected)
        self.assertEqual(len(set(masks.values())),78)

    def test_selections_and_missing_descriptions(self):
        data = t.fields(self.base)
        self.assertEqual(sorted(data),[15,16,17,30,*range(110,129),*range(130,147)])
        self.assertEqual([k for k in sorted(data) if len(data[k])==1],
                         [30,*range(124,129),*range(143,147)])
        self.assertEqual(data[110][0][2],"Sweep")
        self.assertEqual(data[128][0][2],"Triple Shot")
        self.assertEqual(data[130][0][2],"Shadow Weave")
        self.assertEqual(data[146][0][2],"Deathshot")
        rows,calls,shots = t.expected(data)
        self.assertEqual((len(rows),len(calls),len(shots)),(299,102,45))
        self.assertEqual(Counter(k for key,page,k in shots),
                         Counter([*data,*(page[0] for page in t.PAGES)]))
        self.assertTrue(all(offset+count*64<=1920 for offset,count,_,_ in calls))

    def test_changed_parent_or_storage(self):
        for pos in (0x3D2C16,0x3D685D,0x3E94C3+111,0x2BF363,0x2BF48D,0x2B0774,t.TABLE,0x25FCDD):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                altered = bytearray(self.base)
                altered[pos] ^= 1
                t.edits(altered)
