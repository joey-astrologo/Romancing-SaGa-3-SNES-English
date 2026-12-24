"""Compact fixed 10-pixel digits in the two opening roster pages."""
import struct
import unittest

from tools import digits_spruce as d, linden_build


class CharacterAges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=linden_build.build()[1]
        cls.cart=d.apply(cls.base)

    def test_only_roster_and_reserved_storage(self):
        self.assertEqual(d.r.sha(self.cart),"cc699c601902bdb86ccf450e471311e3721ca9c67de68dfb10478dd90375fa51")
        self.assertEqual(len(self.cart),0x400000)
        total=sum(self.cart)&65535
        self.assertEqual(struct.unpack_from("<HH",self.cart,0xffdc),(total^65535,total))
        chunks=d.edits(self.base)
        self.assertTrue(all(p+len(data)<=q for (p,data),(q,_) in zip(chunks,chunks[1:])))
        self.assertEqual(sum(len(data) for p,data in chunks if p not in d.REPLACEMENTS),380)
        self.assertEqual(self.cart[0x3DDFA0],0xff)
        self.assertEqual(self.cart[0x3D97B1],0xff)
        self.assertEqual(self.cart[0x225FB1],0xff)
        for a,b in ((d.DIGITS,d.DIGITS+640),(d.vale.DATA,0x400000),(0x50000,0x60000),
                    (d.vale.ROSTER,d.vale.ROSTER+32)):
            self.assertEqual(self.cart[a:b],self.base[a:b])
        self.assertEqual(self.cart[0x3FFA22:0x3FFA25],bytes.fromhex("4c aa f0"))
        self.assertEqual(self.cart[0x3FF0FC:0x3FF100],bytes.fromhex("5c ac 99 c6"))
        self.assertEqual(struct.unpack_from("<2H",self.cart,d.vale.TIMING),(85,80))

    def test_birch_approved_shape(self):
        # The 120 x 36 grids are the two C01-AGE reference SVGs in Birch.
        original={(x+3+n*16,2*y+j)for n,k in enumerate((2,0))for x,y in d.glyph(self.base,k)for j in (0,1)}
        compact={(x,2*y+j)for x,y in d.layout(self.base,20)for j in (0,1)}
        self.assertEqual((len(original),len(compact)),(92,92))
        self.assertEqual((d.specimen(original),d.specimen(compact)),d.BIRCH)
        # A narrow 1 is centered inside the same fixed grid.
        self.assertEqual(sorted({x for x,y in d.layout(self.base,16)}),[13,14,15,*range(21,29)])

    def test_all_ages_match_native_ink(self):
        for n in range(10,100):
            with self.subTest(age=n):
                ink=d.layout(self.base,n)
                for col,k in enumerate(divmod(n,10)):
                    left=10+10*col
                    pts={(x-left,y)for x,y in ink if left<=x<left+10}
                    ref=d.glyph(self.base,k)
                    width=max(x for x,y in ref)+1
                    self.assertEqual(pts,{(x+(10-width)//2,y) for x,y in ref})
        for age in (0,9,100):
            with self.assertRaises(ValueError):
                d.layout(self.base,age)

    def test_decode_each_actor_pointer_and_tile(self):
        seen=set()
        for i,age in enumerate((20,22,27,33,16,20,19,24)):
            actor=self.cart[d.vale.ROSTER+4*i+1]
            pos=0x3FFA25+3*actor
            addr=int.from_bytes(self.cart[pos:pos+3],"little")-0xC00000
            self.assertEqual(addr,d.MASKS[age])
            seen.add(addr)
            # Model the six store instructions in C6:99AC. Examine the
            # actual cartridge graphics selected by the character ID.
            vram=bytearray(128)
            for j in range(5):
                for p,off in enumerate((22,48,70,96,86,112)):
                    vram[off+2*j]=self.cart[addr+j*6+p]
            self.assertEqual(vram,d.tiles(self.base,age))
            q=d.queue(i,True)
            self.assertEqual(q[11:],d.queue(i,False)[11:])
            self.assertEqual(struct.unpack_from("<HB",q),(0x44ec+128*(i%4),2))
            self.assertEqual(struct.unpack_from("<4H",q,3),tuple(0x226c+64*(i%4)+2*j for j in range(4)))
        self.assertEqual(len(seen),7)

    def test_reject_changed_inputs(self):
        for p in (d.DIGITS,0x59C77,d.vale.ROSTER+2,d.vale.CODE,d.vale.TIMING,
                  0x0699AC,0x3FF0AA,*d.MASKS.values()):
            changed=bytearray(self.base)
            changed[p]^=1
            with self.subTest(position=hex(p)),self.assertRaises(ValueError):
                d.edits(changed)
