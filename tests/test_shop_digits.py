"""Check shop glyphs, table layout, cart guards and paired controller runs."""
import struct
import unittest

from tools import shop_digits as shop


class CompactShop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=shop.skills.apply(shop.skills.CART.read_bytes())
        cls.image=shop.apply(cls.cart)

    def test_cart_guards(self):
        self.assertEqual(shop.r.sha(self.image),shop.TRIAL)
        for addr in (*shop.HOOKS,0x5c4001,0x3e9959,0x3e97cc):
            bad=bytearray(self.cart)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                shop.edits(bad)
        for header in (0xffdc,0x40ffdc):
            value=sum(self.image)&65535
            self.assertEqual(struct.unpack_from("<HH",self.image,header),(value^65535,value))

    def test_six_positions_and_blanks(self):
        data=shop.masks(self.cart)
        for place in range(6):
            self.assertEqual(data[place*1536:place*1536+64],bytes(64))
            for digit in range(10):
                pos=place*1536+32*(2+digit*4)
                row=data[pos:pos+64]
                self.assertFalse(any(row[1::2]))
                ink={(x+8*((place*10+1)//8),y) for x in range(16) for y in range(16)
                     if row[(x//8)*32+2*y] & (128>>(x%8))}
                self.assertEqual(ink,{(x+1+10*place,y) for x,y in shop.digits_alder.glyph(self.cart,digit)})

    def test_all_buy_and_sell_rows(self):
        data=shop.prices(self.cart)
        lookup=struct.unpack_from("<512H",data)
        rows=struct.unpack_from("<256H",self.cart,0x3e9958)
        for idx,ptr in enumerate(lookup):
            n=rows[idx%256]>>(idx//256)
            if n>9999:
                self.assertEqual(ptr,0)
                continue
            self.assertGreaterEqual(ptr,0x7000)
            row=data[ptr-0x6800:ptr-0x6800+192]
            self.assertEqual(len(row),192)
            self.assertFalse(any(row[1::2]))
            ink={(x,y) for x in range(48) for y in range(16)
                 if row[(x//16)*64+(y//8)*32+(x%16//8)*16+2*(y%8)] & (128>>(x%8))}
            expected={(x+35-10*i,y) for i,d in enumerate(reversed(str(n)))
                      for x,y in shop.digits_alder.glyph(self.cart,int(d))}
            self.assertEqual(ink,expected)

    def test_disjoint_uploads(self):
        data=shop.prices(self.cart)
        # Shared digits and symbols, names, header, comparisons, selected item and labels.
        used=set()
        for start,end in ((0,0x42),(0xba,0x26e),(0x2bc,0x340),(0x39c,0x400),
                          (0x340,0x368),(0x2a0,0x2b0)):
            used.update(range(start,end))
        for i in range(18):
            tile,dest,addr,length=(struct.unpack_from("<H",data,0x400+64*k+i*2)[0] for k in range(4))
            self.assertEqual((tile&1023)*8+0x2000,addr+(length-192)//2)
            self.assertEqual(dest+192,0x372c+length)
            self.assertLessEqual(length,960)
            tiles=set(range(tile&1023,(tile&1023)+12))
            self.assertFalse(tiles&used)
            used.update(tiles)

    def test_cold_routes(self):
        report=shop.verify(shop.ROOT,self.cart,self.image)
        routes=report["routes"].values()
        self.assertEqual(sum(r["frames"] for r in routes),4244)
        self.assertEqual(max(r["last_line"] for r in routes),256)
        self.assertEqual(sum(s["fields"] for r in routes for s in r["scenes"]),548)

    def test_catalog_sweep(self):
        stats,panels=shop.catalogs(shop.ROOT.parent/"atlas",self.cart,self.image)
        self.assertEqual(len(panels),40)
        self.assertEqual(stats,dict(prices=298,frames=7880,last_line=259))
