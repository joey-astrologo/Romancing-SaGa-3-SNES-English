"""Check the default actor table, full native widths and both fallbacks."""
import struct
import unittest

from tools import battle_grove as b, brook_build


class GroveActors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=brook_build.build()[1]
        cls.image=b.apply(cls.base)

    def test_guarded_draw_and_existing_measurement(self):
        self.assertEqual(b.r.sha(self.image),"b2f05e34008040857e1ae0a47bf95d8b9ba22546e86d425f8f5b3090a7361b66")
        spans=b.edits(self.base)
        self.assertTrue(all(p+len(data)<=q for (p,data),(q,_) in zip(spans,spans[1:])))
        self.assertEqual(self.image[b.HOOK:b.HOOK+4],bytes.fromhex("22 c0 90 d8"))
        code=self.image[b.CODE:b.TABLE]
        self.assertIn(bytes.fromhex("5c 00 f9 ff"),code)
        self.assertIn(bytes.fromhex("e6 aa 22 00 f9 ff c6 aa"),code)
        for bank in (0xd8,0xd9):
            self.assertEqual(code.count(bytes([0x44,0x7e,bank])),2)
        self.assertEqual(self.image[0x237A5:b.HOOK],self.base[0x237A5:b.HOOK])
        self.assertEqual(self.image[0x3FF800:0x3FFA03],self.base[0x3FF800:0x3FFA03])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_all_eight_actor_rows(self):
        widths=(4,3,2,4,4,4,3,4)
        edge=bytes.fromhex("fc85fc86")*4
        for i,name in enumerate(b.NAMES):
            cells,bank,offset,last,pad=struct.unpack_from("<BBHHH",self.image,b.TABLE+i*8)
            self.assertEqual(cells,widths[i])
            self.assertEqual(offset,32*cells+14)
            self.assertEqual(pad,0)
            end=(bank-0xC0)*65536+last+2
            begin=end-2*(offset+2)
            area=b.MORE if i>=6 else b.TILES
            self.assertTrue(area<=begin<end<=area+(512 if i>=6 else 1536))
            ink,outline,width,_=b.battle_names.layout(name)
            self.assertLessEqual(width,cells*16)
            self.assertEqual(self.image[begin:begin+16],edge)
            self.assertEqual(self.image[begin+offset+2:begin+offset+18],edge)
            for y in range(16):
                for x in range(cells*16):
                    loc=begin+16+(y//8)*(offset+2)+(x//8)*16+2*(y%8)
                    seen=sum(((self.image[loc+j]>>(7-x%8))&1)<<j for j in (0,1))
                    want=1 if (x,y) in ink else 3 if (x,y) in outline else 2*((x+y)&1)
                    self.assertEqual(seen,want,f"{name} {x},{y}")

    def test_changed_sources_and_occupied_storage(self):
        for pos in (0x3D1480,0x3D14BF,0x237A5,b.HOOK,0x3FF900,b.CODE,b.TABLE,b.TILES,b.MORE):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                image=bytearray(self.base)
                image[pos]^=1
                b.edits(image)

    def test_assisted_and_mismatched_names(self):
        cases=b.cases(self.base)
        self.assertEqual(set(cases),{"Mikhail","Monika","Katarina","other"})
        self.assertEqual(cases["other"][1],cases["Mikhail"][1])
        self.assertNotEqual(cases["other"][0],cases["Mikhail"][0])
        self.assertEqual({b.battle_names.layout(b.battle_names.CASES[k])[3] for k in b.CUSTOM},{3,5})
