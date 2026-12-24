"""Compact right-panel HP digit storage, geometry and redraw checks."""
import struct
import unittest

from PIL import Image

from tools import digits_alder as d, roster, spruce_build


class StatusHP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=spruce_build.build()
        cls.base=cls.parent[1]
        cls.changes=d.edits(cls.base)
        cls.image=d.apply(cls.base)

    def test_only_panel_and_compensating_delay(self):
        self.assertEqual(d.r.sha(self.image),"87bec3a494ea148ee82f9d9bd407dfcdd02843df1cec3f3a1b3aaa2044736b00")
        self.assertEqual(len(self.image),0x400000)
        checksum=sum(self.image)&65535
        self.assertEqual(struct.unpack_from("<HH",self.image,0xffdc),(checksum^65535,checksum))
        trial=roster.combine(self.parent,self.changes,replacements=d.REPLACEMENTS)
        self.assertEqual(trial[1],self.image)
        self.assertEqual(d.control(self.parent,trial),self.base)
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        self.assertEqual(self.image[d.ages.DIGITS:d.ages.DIGITS+640],self.base[d.ages.DIGITS:d.ages.DIGITS+640])
        self.assertEqual(self.image[0x3D77C0:0x3D77D1],d.EXTENSION)
        self.assertEqual(struct.unpack_from("<8H",self.image,d.lower.TIMING),(1,1,1,1,1,1,4,3))
        self.assertEqual(sum(len(v)for p,v in self.changes if p not in d.REPLACEMENTS),364)
        for p,v in self.changes:
            if p not in d.REPLACEMENTS and p!=0x3D77C1:
                self.assertEqual(self.image[p-1],255)
        self.assertEqual(self.image[0x23F52E:0x23F531],bytes.fromhex("20 4a f8"))
        self.assertEqual(self.image[0x3D9D99:0x3D9D9D],bytes.fromhex("22 3e f8 e3"))

    def test_all_masks_from_rom_and_fixed_pitch(self):
        masks=[]
        for n in range(11):
            a=d.POINTERS+3*n
            addr=int.from_bytes(self.image[a:a+3],"little")-0xc00000
            self.assertEqual(addr,d.LOW+10*n if n<6 else d.HIGH+10*(n-6))
            masks.append(self.image[addr:addr+10])
        self.assertEqual(masks[0],bytes(10))
        # Independently model the four tile writes per row using the
        # actual mask table selected by the 65816, including internal zeros.
        for n in range(1000):
            columns=[masks[0]if c==" "else masks[1+int(c)]for c in f"{n:3d}"]
            actual=bytearray(128)
            for y,(a,b,c) in enumerate(zip(*columns)):
                offset=2*y+6 if y<5 else 32+2*(y-5)
                actual[offset]=a
                actual[offset+16]=b>>2
                actual[offset+64]=((b<<6)|(c>>4))&255
                actual[offset+80]=(c<<4)&255
            self.assertEqual(bytes(actual),d.tiles(self.base,n),n)
        self.assertEqual({x for x,y in d.layout(self.base,1)},{22,23,24})
        self.assertEqual({x for x,y in d.layout(self.base,111)},{2,3,4,12,13,14,22,23,24})
        for n in (-1,1000):
            with self.assertRaises(ValueError):
                d.layout(self.base,n)

    def test_birch_masks_and_neighbors(self):
        shots=[]
        for compact in (False,True):
            shot=Image.new("RGB",(512,448),(188,180,143))
            for i,n in enumerate((1,7,0)):
                ink=d.ages.glyph(self.base,n)
                width=1+max(x for x,y in ink)
                x0=319+i*10+(10-width)//2 if compact else 304+i*16+(5,4,3)[i]
                for x,y in ink:
                    for j in (0,1):
                        shot.putpixel((x+x0,94+2*y+j),(8,8,8))
            shots.append(shot)
        self.assertEqual(tuple(d.ages.specimen(d.ink(s))for s in shots),d.BIRCH)
        self.assertEqual(d.check_hp(*shots,image=self.base),170)
        with self.assertRaises(ValueError):
            d.check_hp(*shots,image=self.base,hp=17)
        for x,color in ((304,(9,9,9)),(339,(8,8,8))):
            changed=shots[1].copy()
            changed.putpixel((x,104),color)
            with self.assertRaises(ValueError):
                d.check_hp(shots[0],changed,image=self.base)

    def test_all_titles_and_sex_leave_spare_cells(self):
        for title in d.panel.titles(self.image):
            for index in range(3):
                header=d.panel.expected_header(title,index)
                self.assertEqual(header[384:512]+header[576:],bytes(192))
        self.assertEqual(self.image[0x23F870:0x23F881],
                         bytes.fromhex("D3 48 03 24 22 26 22 18 22 1A 22 1C 22 1E 22 FF 00"))

    def test_corrupt_storage_rejected(self):
        for pos in [0x52e70,0x23fa37,0x5d84e,d.ages.DIGITS,d.panel.TABLE+3,d.panel.TABLE+283,*[p for p,v in self.changes]]:
            changed=bytearray(self.base)
            changed[pos]^=1
            with self.subTest(position=hex(pos)),self.assertRaises(ValueError):
                d.edits(changed)

    def test_temporary_reset_fixture_is_separate(self):
        img=d.fixture(self.image)
        self.assertEqual(img[0xfffc:0xfffe],bytes.fromhex("00 80"))
        self.assertEqual(img[0x802e:0x8033],bytes.fromhex("22 bb 4b ea ea"))
        self.assertEqual(self.image[0x8000:0x8040],self.base[0x8000:0x8040])
        self.assertEqual(self.image[0xfffc:0xfffe],self.base[0xfffc:0xfffe])
        self.assertEqual(img[0x10000:],self.image[0x10000:])
