"""Relay reader compatibility, three weapon lists and exact Bold masks."""
from collections import Counter
import struct
import unittest

from tools import relay_build, tech_list as t


class TechniqueList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = relay_build.build()[1]
        cls.image = t.apply(cls.base)

    def test_guarded_reader_extension(self):
        self.assertEqual(t.r.sha(self.image),"af08564f34ce83391cdee23661de1f9eceddb6d425865108e8b10240a79fe623")
        spans = t.edits(self.base)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(len(dict(spans)[0x2BF300]),338)
        self.assertEqual(self.image[0x2BF30E:0x2BF311],bytes.fromhex("4c 52 f4"))
        self.assertEqual(self.image[0x2BF311:0x2BF452],self.base[0x2BF311:0x2BF452])
        self.assertEqual(self.image[0x2BF500:0x2BF9D0],self.base[0x2BF500:0x2BF9D0])
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_decode_packed_masks(self):
        expected = {ptr:(count,text) for k,ptr,count,text in t.entries(self.base)}
        self.assertEqual(len(expected),110)
        for addr in range(t.TABLE,t.TABLE+880,8):
            ptr,count,low,bank,columns,height = struct.unpack_from("<HBHBBB",self.image,addr)
            n,text = expected.pop(ptr)
            self.assertEqual(n,count)
            self.assertEqual(ptr<0x6000,addr<t.TABLE+51*8)
            pos = (bank-0xC0)*65536+low
            self.assertTrue(any(a<=pos and pos+columns*height<=a+size for a,size in t.AREAS))
            pixels = {(x+1,y+1) for x in range(columns*8) for y in range(height)
                      if self.image[pos+(x//8)*height+y]&(128>>(x%8))}
            want,width = t.latin.compose(text,t.batch.FONT)
            self.assertEqual(want,pixels)
            self.assertLessEqual(width,16*n)
        self.assertFalse(expected)

    def test_selections_and_missing_descriptions(self):
        data = t.fields(self.base)
        self.assertEqual(sorted(data),[*range(15,39),*range(40,71),110])
        self.assertEqual([k for k in sorted(data) if len(data[k])==1],
                         [*range(30,39),*range(52,56),68,69,70])
        rows,calls,shots = t.expected(data)
        self.assertEqual((len(rows),len(calls),len(shots)),(395,131,63))
        self.assertEqual(Counter(k for key,page,k in shots),
                         Counter([*data,*(page[0] for page in t.PAGES)]))
        self.assertTrue(all(offset+count*64<=1920 for offset,count,_,_ in calls))

    def test_changed_parent_or_storage(self):
        for pos in (0x3D2856,0x3D62B6,0x3E94C3+16,0x2BF300,0x2BF452,t.TABLE,0x19E394):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                altered = bytearray(self.base)
                altered[pos] ^= 1
                t.edits(altered)
