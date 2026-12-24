"""Harbor reader compatibility, club and shortsword skills and exact Bold masks."""
from collections import Counter
import struct
import unittest

from tools import harbor_build, tech_more as t


class MoreTechniques(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = harbor_build.build()[1]
        cls.image = t.apply(cls.base)

    def test_guarded_reader_extension(self):
        self.assertEqual(t.r.sha(self.image),"fe3eb1f8cb45732f50651ab9c5cdf810be092c0ea4607e24a246e2c95ea5e624")
        spans = t.edits(self.base)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(len(dict(spans)[0x2BF452]),59)
        self.assertEqual(self.image[0x2BF452:0x2BF455],bytes.fromhex("4c 8d f4"))
        self.assertEqual(self.image[0x2BF455:0x2BF48D],self.base[0x2BF455:0x2BF48D])
        self.assertEqual(self.image[0x2BF500:t.TABLE],self.base[0x2BF500:t.TABLE])
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_decode_packed_masks(self):
        expected = {ptr:(count,text) for k,ptr,count,text in t.entries(self.base)}
        self.assertEqual(len(expected),75)
        for addr in range(t.TABLE,t.TABLE+600,8):
            ptr,count,low,bank,columns,height = struct.unpack_from("<HBHBBB",self.image,addr)
            n,text = expected.pop(ptr)
            self.assertEqual(n,count)
            self.assertEqual(ptr<0x6000,addr<t.TABLE+36*8)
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
        self.assertEqual(sorted(data),[15,16,17,39,*range(73,108),110])
        self.assertEqual([k for k in sorted(data) if len(data[k])==1],
                         [39,*range(84,93),104,105,106,107])
        self.assertEqual(data[39][0][2],"(Power Slash)")
        self.assertEqual(data[89][0][2],"Quick Draw")
        self.assertEqual(data[87][0][2],data[105][0][2])
        self.assertEqual(data[87][0][2],"Hunter's Fury")
        rows,calls,shots = t.expected(data)
        self.assertEqual((len(rows),len(calls),len(shots)),(273,89,45))
        self.assertEqual(Counter(k for key,page,k in shots),
                         Counter([*data,*(page[0] for page in t.PAGES)]))
        self.assertTrue(all(offset+count*64<=1920 for offset,count,_,_ in calls))

    def test_changed_parent_or_storage(self):
        for pos in (0x3D2946,0x3D2A9A,0x3D660D,0x3E94C3+73,0x2BF452,0x2BF48D,t.TABLE,0x39ECC0):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                altered = bytearray(self.base)
                altered[pos] ^= 1
                t.edits(altered)
