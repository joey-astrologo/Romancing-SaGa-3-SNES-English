"""All six spell schools, Bold masks and assisted list navigation."""
import struct
import unittest

from tools import atlas_build, spell_list as t


class SpellList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = atlas_build.build()[1]
        cls.image = t.apply(cls.base)
        cls.data = t.fields(cls.base)

    def test_atlas_placements(self):
        self.assertEqual(t.r.sha(self.image),"5aec4aee35a9012073fefec227e92658aa44aa6dd60cb8260024730c5ffb6e2e")
        spans = t.edits(self.base)
        self.assertEqual(len(spans),15)
        self.assertTrue(all(a+len(data)<=b for (a,data),(b,_) in zip(spans,spans[1:])))
        self.assertEqual(self.image[0x52FD1:0x53000],self.base[0x52FD1:0x53000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_all_records_decode(self):
        expected = {ptr:(count,text) for k,ptr,count,text in t.entries(self.base)}
        self.assertEqual(len(expected),109)
        for addr in range(0x2BF500,0x2BF868,8):
            ptr,count,low,bank,columns,height = struct.unpack_from("<HBHBBB",self.image,addr)
            n,text = expected.pop(ptr)
            self.assertEqual(n,count)
            pos = (bank-0xC0)*65536+low
            self.assertTrue(any(a<=pos and pos+columns*height<=b for a,b in t.AREAS))
            pixels = {(x+1,y+1) for x in range(columns*8) for y in range(height)
                      if self.image[pos+(x//8)*height+y]&(128>>(x%8))}
            want,width = t.latin.compose(text,t.batch.FONT)
            self.assertEqual(want,pixels)
            self.assertLessEqual(width,16*n)
        self.assertFalse(expected)

    def test_coverage_and_wrap(self):
        self.assertEqual(sorted(self.data),list(range(170,212)))
        self.assertEqual(self.data[191],(t.spell_menu.NAME,t.spell_menu.HELP))
        rows,calls,shots = t.expected(self.data)
        self.assertEqual((len(rows),len(calls),len(shots)),(340,119,48))
        self.assertEqual([k for key,first,k in shots if key.startswith("wrap")],list(range(170,212,7)))
        self.assertEqual({k for key,first,k in shots},set(self.data))
        self.assertTrue(all(offset+count*64<=1920 for offset,count,_,_ in calls))

    def test_changed_data_or_overlap(self):
        for pos in (0x3D2E64,0x3D6C99,0x3E94C3+170,0x5D7A3,0x5DDA0,0x52945,0x2BF500,0x26DB50):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                altered = bytearray(self.base)
                altered[pos] ^= 1
                t.edits(altered)
