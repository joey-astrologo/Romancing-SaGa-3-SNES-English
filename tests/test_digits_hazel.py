"""Digital masks, palette, layout and local redirects for equipment LP."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from tools import alder_build, digits_hazel as d, roster


class StatusLP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=alder_build.build()
        cls.base=cls.parent[1]
        cls.changes=d.edits(cls.base)
        cls.image=d.apply(cls.base)

    def test_five_guarded_replacements_and_number_packet(self):
        self.assertEqual(d.r.sha(self.image),"a23ce212b339e7205147c624ccfec645336e47f757d208d6cced8a78e376e309")
        self.assertEqual(len(self.image),0x400000)
        checksum=sum(self.image)&65535
        self.assertEqual(struct.unpack_from("<HH",self.image,0xffdc),(checksum^65535,checksum))
        self.assertEqual([pos for pos,data in self.changes],sorted([*d.REPLACEMENTS,0x3d9dc8]))
        self.assertEqual([(pos,len(data)) for pos,data in self.changes],
                         [(0x52e45,43),(0x23f460,1260),(0x3d7290,1216),(0x3d7750,113),(0x3d9cb0,279),(0x3d9dc8,40)])
        trial=roster.combine(self.parent,self.changes,replacements=d.REPLACEMENTS)
        self.assertEqual(trial[1],self.image)
        self.assertEqual(d.control(self.parent,trial),self.base)
        self.assertEqual(self.image[0x23f84a:0x23f854],self.base[0x23f84a:0x23f854])
        self.assertEqual(self.image[0x23fc80:0x23fc90],self.base[0x23fc80:0x23fc90])
        self.assertEqual(self.image[0x2f0000:0x300000],self.base[0x2f0000:0x300000])

    def test_repacked_labels_match_every_original_cell(self):
        # Decode all 38 visible stat label cells through their two maps.
        panel=self.image[0x3d7290:0x3d7670]
        original=self.base[0x3d7290:0x3d7750]
        layout=self.image[0x3d7750:0x3d77c0]
        i=0
        used=set()
        rebuilt=bytearray()
        for x,y,n,_ in d.panel.FIELDS:
            self.assertEqual(layout[i:i+3],bytes((x,y,n)))
            i+=3
            for _ in range(n):
                tile=struct.unpack_from("<H",layout,i)[0]
                self.assertEqual(tile%4,0)
                index=(tile-0x238)//4
                self.assertIn(index,range(31))
                rebuilt.extend(panel[index*32:index*32+32])
                used.add(index)
                i+=2
        self.assertEqual(bytes(rebuilt),original)
        self.assertEqual(used,set(range(31)))
        self.assertEqual(i,112)
        self.assertEqual(self.image[0x3d77c0:0x3d77d1],d.hp.EXTENSION)
        for title in d.panel.titles(self.image):
            for sex in range(3):
                head=d.panel.expected_header(title,sex)
                self.assertEqual(head[576:],bytes(64))

    def test_shared_defense_and_sex_source_preserved(self):
        # The confirmation screen copies the first 352 bytes directly, even
        # when the equipment menu uses a different tile map for the same cells.
        from tools import profile_guard
        profile_guard.sources(self.image)
        self.assertEqual(self.base[0x3d7290:0x3d73f0],self.image[0x3d7290:0x3d73f0])
        self.assertEqual(self.base[0x23fa37:0x23faa9],self.image[0x23fa37:0x23faa9])
        self.assertEqual(self.image[0x3d7670:0x3d7674],bytes.fromhex("22 bb 4b ea"))
        self.assertEqual(self.image[0x3d9dc7:0x3d9dcb],bytes.fromhex("ff ff 48 03"))
        for offset in (0,4*32,8*32,351):
            broken=bytearray(self.image)
            broken[0x3d7290+offset]^=1
            with self.assertRaises(ValueError):
                profile_guard.sources(broken)

    def test_all_supported_masks_from_cartridge_pointers(self):
        def glyph(n):
            pos=d.hp.POINTERS+3*n
            source=int.from_bytes(self.image[pos:pos+3],"little")-0xc00000
            return self.image[source:source+10]
        self.assertEqual(glyph(0),bytes(10))
        for n in range(100):
            expected=bytearray(256)
            for start,value in ((16,n),(128,99-n)):
                tens,units=divmod(value,10)
                for y,(a,b) in enumerate(zip(glyph(tens+1 if tens else 0),glyph(units+1))):
                    off=start+(6+2*y if y<5 else 32+2*(y-5))
                    expected[off]=a>>2
                    expected[off+(48 if start==16 else 16)]=((a<<6)|(b>>4))&255
                    expected[off+64]=(b<<4)&255
            self.assertEqual(d.tiles(self.base,(n,99-n)),bytes(expected),n)
        for offset,maximum in ((10,False),(2,True)):
            one=d.layout(self.image,1,maximum)
            self.assertEqual(d.layout(self.image,11,maximum),one|{(x-10,y) for x,y in one})
            self.assertEqual({x for x,y in one},{offset+12,offset+13,offset+14})
        for bad in (-1,100,"1"):
            with self.assertRaises(ValueError):
                d.layout(self.image,bad)

    def test_warning_thresholds_and_map_rows(self):
        for pair,palette in (((10,10),0),((0,10),2),((3,12),2),((4,12),1),((65,90),2),((89,99),1),((7,7),0)):
            raw=bytearray(384)
            for row in (0,1):
                delta=2*row
                px=0x400*palette
                struct.pack_into("<5H",raw,306+64*row,0x2228+px+delta,0x222c+px+delta,0x202e+delta,
                                 0x2230+delta,0x2234+delta)
            d._lp_map(raw,pair,True)
            for at in (307,308,312,315,370,373,377,378):
                corrupt=bytearray(raw)
                corrupt[at]^=4
                with self.assertRaises(ValueError):
                    d._lp_map(corrupt,pair,True)

    def test_screen_masks_and_warning_colors(self):
        for pair,color in (((10,10),(8,8,8)),((0,10),(255,0,0)),((7,10),(0,0,255))):
            shots=[]
            for compact in (False,True):
                shot=Image.new("RGB",(512,448),d.BACKGROUND[0])
                for j,(value,box) in enumerate(zip(pair,d.BOXES)):
                    for x,y in d.layout(self.image,value,bool(j),compact=compact):
                        for dy in range(2):
                            shot.putpixel((box[0]+x,94+2*y+dy),color if not j else (8,8,8))
                shots.append(shot)
            d._check_pair(*shots,self.image,pair)
            for x in (399,400,420,435,447,449,471,482):
                corrupt=shots[1].copy()
                corrupt.putpixel((x,98),(0,0,255))
                with self.assertRaises(ValueError):
                    d._check_pair(shots[0],corrupt,self.image,pair)

    def test_guard_dependencies(self):
        for pos in (*d.REPLACEMENTS,0x3d9dc7,0x3d9de6,0x5d688,0x5d818,0x5d84e,0x23fa09,0x52e70,d.panel.TABLE,
                    d.hp.LOW,d.hp.HIGH,d.hp.POINTERS,d.hp.ages.DIGITS,0x3d77d0,0x2a4bbb,0x2296be,0x39afb9):
            cart=bytearray(self.base)
            cart[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                d.edits(cart)
        with self.assertRaises(ValueError):
            d.edits(self.image)

    def test_only_the_slow_full_redraw_can_change_the_clock(self):
        with TemporaryDirectory() as tmp:
            left,right=Path(tmp)/"before",Path(tmp)/"after"
            left.mkdir()
            right.mkdir()
            data=bytearray(1024)
            data[781]=58
            (left/"1.bin").write_bytes(data)
            (right/"1.bin").write_bytes(data)
            d._party(left,right,1)
            data[780:782]=bytes((1,0))
            (right/"1.bin").write_bytes(data)
            d._party(left,right,1,fallback_switches=1)
            with self.assertRaises(ValueError):
                d._party(left,right,1)
            data[24]=1
            (right/"1.bin").write_bytes(data)
            with self.assertRaises(ValueError):
                d._party(left,right,1,fallback_switches=1)

    def test_bench_separate_from_game(self):
        test=d.fixture(self.image)
        self.assertEqual(test[0xfffc:0xfffe],bytes.fromhex("00 80"))
        self.assertEqual(test[0x802e:0x8037],bytes.fromhex("22 70 76 fd ea e8 e0 00 01"))
        self.assertEqual(test[0x10000:],self.image[0x10000:])
        self.assertEqual(self.image[0x8000:0x8040],self.base[0x8000:0x8040])
        self.assertEqual(self.image[0xfffc:0xfffe],self.base[0xfffc:0xfffe])
