"""Independent checks of MP tile reuse, queue layout and shared title graphics."""
import struct
import unittest

from PIL import Image
from tools import digits_juniper as mp, juniper_columns, profile_guard, roster, rowan_build


class EquipmentMP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rowan=rowan_build.build()
        cls.parent=juniper_columns.build(cls.rowan)
        cls.base=cls.parent[1]
        cls.changes=mp.edits(cls.base)
        cls.image=mp.apply(cls.base)

    def test_guarded_composition(self):
        self.assertEqual(mp.r.sha(self.base),"ab10a2d892679f884aa38346e53f0529252a4997fefe9d7df59dbea35a3fbb22")
        self.assertEqual(mp.r.sha(self.image),"319ca89cb0dc4e0d5edc26fa353c8e58748a6b4b38f9876e7058e9f7b74a645c")
        trial=roster.combine(self.parent,self.changes,replacements=mp.REPLACEMENTS)
        self.assertEqual(trial[1],self.image)
        self.assertEqual(mp.control(self.parent,trial),self.base)
        self.assertEqual(len(self.image),0x400000)
        self.assertEqual(dict((p,len(data)) for p,data in self.changes),{**mp.LENGTHS,0x1d108:320})
        self.assertEqual(self.base[0x1d108:0x1d248],b"\xff"*320)
        self.assertEqual(self.image[0x3d7290:0x3d73f0],self.base[0x3d7290:0x3d73f0])
        profile_guard.sources(self.image)
        for pos in (*mp.REPLACEMENTS,0x3d73ef,0x3d7631,mp.CODE,mp.CODE+319,mp.panel.TABLE,
                    0x215dc1,0x3d77d2,0xce9de,0x5d688,0x5d818,0x39afb9,mp.hp.HIGH):
            changed=bytearray(self.base)
            changed[pos]^=1
            with self.subTest(offset=hex(pos)),self.assertRaises(ValueError):
                mp.edits(changed)
        with self.assertRaises(ValueError):
            mp.edits(self.image)
        for opcode in ("22","5c"):
            changed=bytearray(self.base)
            changed[0x10000:0x10004]=bytes.fromhex(opcode+" c1 5d e1")
            with self.assertRaisesRegex(ValueError,"WP caller"):
                mp.edits(changed)

    def test_original_label_cells_in_their_new_positions(self):
        # Reconstruct the loader's three source chunks without using the
        # verification module's deduplication or tile-number conversion.
        data=self.image
        loaded=data[0x3d7290:0x3d7370]+data[0x3d7390:0x3d73d0]+data[0x3d73f0:0x3d7630]
        self.assertEqual(len(loaded),27*32)
        self.assertEqual(loaded,mp.labels()[::2])
        used=set()
        cursor=mp.panel.LAYOUT
        for x,y,n,label in mp.panel.FIELDS:
            self.assertEqual(data[cursor:cursor+3],bytes((x,y,n)))
            cursor+=3
            block=bytearray()
            for tile in struct.unpack_from(f"<{n}H",data,cursor):
                if not tile:
                    block.extend(bytes(32))
                else:
                    self.assertIn(tile,range(0x254,0x2c0,4))
                    used.add(tile)
                    p=(tile-0x254)*8
                    block.extend(loaded[p:p+32])
            cursor+=2*n
            if label in ("Tech","Spell"):
                expected=bytes(32)+mp.panel.tiles("WP" if label=="Tech" else "MP",2)[::2]
            else:
                expected=mp.panel.tiles(label,n)[::2]
            self.assertEqual(block,expected,label)
        self.assertEqual(used,set(range(0x254,0x2c0,4)))
        self.assertEqual(cursor,0x3d77c0)
        self.assertEqual(data[cursor:cursor+17],mp.EXTENSION)

    def test_three_digit_tail_cannot_overwrite_portrait(self):
        magic=mp.wp.tiles(self.image,(255,255))
        self.assertTrue(any(magic[-64:]))
        for title in mp.panel.titles(self.image):
            for sex in range(3):
                data=mp._panel(self.image,title,sex,999,(100,100),(255,255))
                self.assertEqual(len(data),3072)
                self.assertEqual(data[:384],mp.panel.tiles(title,6))
                self.assertEqual(data[512:576],mp.panel.tiles(mp.panel.SEX[sex],1))
                self.assertEqual(data[576:640],magic[-64:])
                self.assertEqual(data[1152:1344],magic[:192])
                self.assertEqual(data[1344:],mp.labels())

    def test_wp_and_mp_slash_gaps_and_colors(self):
        for pair,expected in (((0,0),(5,5)),((6,6),(5,5)),((9,10),(5,7)),((255,255),(5,3))):
            glyphs=[mp.wp.layout(self.image,v,bool(i)) for i,v in enumerate(pair)]
            self.assertEqual((384-336-max(x for x,y in glyphs[0]),
                              400+min(x for x,y in glyphs[1])-397),expected)
        for pair,color in (((0,0),0),((0,9),2),((2,10),2),((9,10),1),((63,252),2),((64,255),1)):
            packet=mp.packet((10,10),(26,26),pair)
            self.assertEqual(len(packet),99)
            self.assertEqual(packet[67:70],bytes.fromhex("55 49 03"))
            self.assertEqual(packet[82:85],bytes.fromhex("59 49 03"))
            self.assertEqual(struct.unpack_from("<6H",packet,70),
                             tuple(v+1024*color for v in (0x2000,0x2000,0x2248,0x224a,0x224c,0x224e)))
            self.assertEqual(struct.unpack_from("<6H",packet,85),(0x2250,0x2252,0x2224,0x2226,0x2000,0x2000))
            self.assertEqual(packet[97:],b"\xff\x00")

    def test_labels_slash_and_portrait_remain_visible(self):
        images=[]
        for compact in (False,True):
            screen=Image.new("RGB",(512,448),mp.lp.BACKGROUND[0])
            for i,box in enumerate(mp.BOXES):
                for x,y in mp.wp.layout(self.image,255,bool(i),compact=compact):
                    for dy in (0,1):
                        screen.putpixel((x+box[0],box[1]+2*y+dy),mp.lp.COLORS[0])
            images.append(screen)
        mp._pixels(*images,self.image,(255,255))
        for x,y in ((300,158),(304,175),(310,147),(336,180),(374,175),(385,177),(418,178),(492,53)):
            trial=images[1].copy()
            trial.putpixel((x,y),mp.lp.COLORS[2])
            with self.assertRaises(ValueError):
                mp._pixels(images[0],trial,self.image,(255,255))

    def test_next_list_inherits_expected_bytes(self):
        for actor,wp,value in (("Thomas",11,6),("Khalid",26,0)):
            old,new=mp.prior_panel(self.rowan[1],self.image,actor)
            args=("Loanne Noble",1,145,(wp,wp))
            self.assertEqual(old,mp.wp._panel(self.rowan[1],*args)[640:1920])
            self.assertEqual(new,mp._panel(self.image,*args,(value,value))[640:1920])
