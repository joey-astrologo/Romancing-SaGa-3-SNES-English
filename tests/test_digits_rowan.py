"""Profile, menu layout and ten-pixel Tech number regressions."""
import struct
import unittest
from PIL import Image

from tools import batch, digits_rowan as d, digits_rowan_crowns as crowns, hazel_build, latin, roster


class TechPoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=hazel_build.build()
        cls.base=cls.parent[1]
        cls.changes=d.edits(cls.base)
        cls.image=d.apply(cls.base)

    def test_only_guarded_spans_and_reserved_slots(self):
        self.assertEqual(d.r.sha(self.base),"7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705")
        self.assertEqual(d.r.sha(self.image),"a27c2ba59ff56154e3a9c4777f60acc916d2ee3c106e69caee9e5934c40c170e")
        self.assertEqual(len(self.image),0x400000)
        total=sum(self.image)&65535
        self.assertEqual(struct.unpack_from("<HH",self.image,0xffdc),(total^65535,total))
        trial=roster.combine(self.parent,self.changes,replacements=d.REPLACEMENTS)
        self.assertEqual(trial[1],self.image)
        self.assertEqual(d.control(self.parent,trial),self.base)
        added=[(p,len(chunk)) for p,chunk in self.changes if p not in d.REPLACEMENTS]
        self.assertEqual(added,sorted(d.SLOTS))
        self.assertEqual(sum(n for _,n in added),244)
        for p,n in added:
            self.assertEqual(self.base[p-1:p+n],bytes([255])*(n+1))
            self.assertEqual(self.image[p-1],255)
        for bank in (0x2d,0x2f):
            self.assertEqual(self.base[bank<<16:(bank+1)<<16],self.image[bank<<16:(bank+1)<<16])

    def test_relocate_shared_hp_without_reopening_sprite_bytes(self):
        hp=d.rowan_hp
        base=self.image
        old=hp.OLD
        caller=hp.CALLER
        new=hp.NEW
        payload=hp.edits(base)
        self.assertEqual([(p,len(data)) for p,data in payload],[(old,68),(caller,69),(new,68)])
        tech=roster.combine(self.parent,self.changes,replacements=d.REPLACEMENTS)
        trial=roster.combine(tech,payload,replacements=hp.REPLACEMENTS)
        cart=trial[1]
        self.assertEqual(d.r.sha(cart),"8d7dd9c0b4949c02daa604ff5ab5434064c44cb965378f8d8976c0d4c06df6c8")
        self.assertEqual(hp.verify(cart)["jump"],"EA4BF1")
        self.assertEqual(cart[0x229569:0x229738],self.parent[0][0x229569:0x229738])
        self.assertEqual(cart[new:new+68],base[old:old+68])
        self.assertEqual(cart[caller+54:caller+58],bytes.fromhex("5c 60 5f ed"))
        self.assertEqual(cart[0x229738:0x23f453],self.base[0x229738:0x23f453])
        ctl=d.control(self.parent,trial)
        self.assertEqual(ctl,d._patch(self.base,hp.edits(self.base)))
        self.assertEqual(d.apply(ctl),cart)
        for pos in (old,old+67,caller,caller+55,caller+68,new,new+67):
            corrupt=bytearray(ctl)
            corrupt[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                d.edits(corrupt)
        for pos in (old+2,caller+3,new-1,new+12,new+68):
            corrupt=bytearray(base)
            corrupt[pos]^=1
            with self.assertRaises(ValueError):
                hp.edits(corrupt)

    def test_every_profile_source_unchanged(self):
        d.profile_guard.sources(self.image)
        for a,b in ((0x3d7290,0x3d7670),(0x23fa00,0x23fce1),(0x23fcfb,0x240000),(0x23f460,0x23f83e),
                    (0x23f84a,0x23f854),(0x52e45,0x52e80),(0x3d9e00,0x3d9f24)):
            self.assertEqual(self.base[a:b],self.image[a:b])
        self.assertEqual(self.image[0x3d7370:0x3d7390],bytes(32))
        self.assertEqual(self.image[0x3d73d0:0x3d73f0],bytes(32))

    def test_all_38_label_cells_match_after_one_blank_is_skipped(self):
        old=d.panel.DATA
        packed=self.image[old:old+320]+self.image[old+352:old+992]
        k=d.panel.LAYOUT
        used=set()
        for x,y,n,text in d.panel.FIELDS:
            self.assertEqual(self.image[k:k+3],bytes((x,y,n)))
            k+=3
            data=bytearray()
            for _ in range(n):
                tile=struct.unpack_from("<H",self.image,k)[0]
                self.assertEqual(tile%4,0)
                index=(tile-0x248)//4
                self.assertIn(index,range(30))
                used.add(index)
                data.extend(packed[index*32:index*32+32])
                k+=2
            self.assertEqual(data,d.panel.tiles(text,n)[::2],text)
        self.assertEqual(used,set(range(30)))
        self.assertEqual(k,0x3d77c0)
        for title in d.panel.titles(self.image):
            for sex in range(3):
                body=d._panel(self.image,title,sex,999,(255,255))
                self.assertEqual(len(body),3072)
                self.assertEqual(body[576:640],bytes(64))
                self.assertEqual(body[1152::2],packed)

    def test_256_current_and_maximum_masks(self):
        # Independently decode the two planes and derive the leading
        # position from the count of printed digits on each side.
        for n in range(256):
            payload=d.tiles(self.image,(n,n))
            for j,start in enumerate((30-10*len(str(n)),2 if n<100 else 0)):
                expected={(x+start+10*i,y) for i,c in enumerate(str(n))
                          for x,y in d.hp.glyph(self.image,int(c))}
                raw=payload[j*128:j*128+128]
                self.assertFalse(any(raw[1::2]))
                actual={(x,y) for x in range(32)for y in range(16)
                        if raw[64*(x//16)+16*((x//8)%2)+32*(y//8)+2*(y%8)] & (128>>(x%8))}
                self.assertEqual(expected,actual,n)
        for invalid in (-1,256):
            with self.assertRaises(ValueError):
                d.layout(self.image,invalid)

    def test_approved_slash_gaps(self):
        # The original slash occupies X 385..396 inclusive.
        for pair,gaps in (((0,0),(5,5)),((9,9),(5,5)),((9,10),(5,7)),((26,26),(5,5)),
                          ((10,100),(5,5)),((255,255),(5,3))):
            before=384-336-max(x for x,y in d.layout(self.image,pair[0]))
            after=400+min(x for x,y in d.layout(self.image,pair[1],True))-397
            self.assertEqual((before,after),gaps)
        self.assertEqual(d.layout(self.image,9,True),{(x+2,y) for x,y in d.hp.glyph(self.image,9)})

    def test_crown_previews_allow_three_digits_without_touching_neighboring_fields(self):
        expected={99:(33,27),255:(23,11)}
        for variant,words in crowns.PREVIEWS.items():
            base=Image.new("RGB",(512,448),d.lp.BACKGROUND[0])
            jp=base.copy()
            trial=base.copy()
            for row,word in enumerate(words):
                y0=126+32*row
                for screen in (jp,trial):
                    screen.putpixel((299,y0+15),(200,120,80))
                text=latin.compose(word,batch.FONT)[0]
                self.assertEqual(303+min(x for x,y in text)-300,4)
                for x,y in text:
                    for dy in (0,1):
                        trial.putpixel((303+x,y0+2*y+dy),d.lp.COLORS[0])
                for points,maximum in crowns.VALUES:
                    end=303+max(x for x,y in text)
                    start=336+min(x for x,y in d.layout(self.image,points,compact=row==0))
                    self.assertGreaterEqual(start-end-1,11)
                    if variant=="moved":
                        self.assertEqual(start-end-1,expected[points][row])
            crowns._labels(trial,jp,base,variant)
            for x in (299,304,336):
                changed=trial.copy()
                changed.putpixel((x,141),(248,248,8))
                if x==304:
                    changed.putpixel((x,141),d.lp.COLORS[0] if trial.getpixel((x,141))!=d.lp.COLORS[0]
                                     else d.lp.BACKGROUND[0])
                with self.assertRaises(ValueError):
                    crowns._labels(changed,jp,base,variant)

    def test_both_crowns_keep_numbers_and_warning_color(self):
        for points,maximum in crowns.VALUES:
            for active in (0,1):
                pairs=[(0,0),(0,0)]
                pairs[active]=(points,maximum)
                screen=Image.new("RGB",(512,448),d.lp.BACKGROUND[0])
                for row,pair in enumerate(pairs):
                    for j,n in enumerate(pair):
                        ink=d.lp.COLORS[int(not j and pair[0]!=pair[1])]
                        for x,y in d.layout(self.image,n,bool(j),compact=row==0):
                            for dy in (0,1):
                                screen.putpixel((336+64*j+x,126+32*row+2*y+dy),ink)
                crowns._numbers(screen,self.image,"moved",pairs)
                screen.putpixel((336,126+32*active),d.lp.COLORS[2])
                with self.assertRaises(ValueError):
                    crowns._numbers(screen,self.image,"moved",pairs)

    def test_map_palette_and_neighbors(self):
        for pair,color in (((9,9),0),((9,10),1),((2,10),2),((25,100),2),((26,100),1),((65,99),1)):
            raw=bytearray(128)
            for row in (0,1):
                struct.pack_into("<7H",raw,42+64*row,
                    *(tile+2*row+0x400*color for tile in (0x2224,0x2238,0x223c)),
                    0x202e+2*row,0x2240+2*row,0x2244+2*row,0x2224+2*row)
            d._cell_map(raw,pair,True)
            raw[47]^=4
            with self.assertRaises(ValueError):
                d._cell_map(raw,pair,True)
        shots=[]
        for compact in (False,True):
            screen=Image.new("RGB",(512,448),d.lp.BACKGROUND[0])
            for j,box in enumerate(d.BOXES):
                for x,y in d.layout(self.image,9,bool(j),compact=compact):
                    for dy in (0,1):
                        screen.putpixel((box[0]+x,126+2*y+dy),d.lp.COLORS[0])
            shots.append(screen)
        d._pixels(*shots,self.image,(9,9))
        for x in (308,336,370,385,395,402,444,448):
            altered=shots[1].copy()
            altered.putpixel((x,139),d.lp.COLORS[2])
            with self.assertRaises(ValueError):
                d._pixels(shots[0],altered,self.image,(9,9))

    def test_guarded_data_cannot_be_overwritten(self):
        for offset in (*d.REPLACEMENTS,0x3d7370,0x3d73d0,0x5d6ab,0x5d818,0x23fa37,0x3d9dc8,
                       d.hp.POINTERS,d.hp.HIGH,d.hp.LOW,*(p-1 for p,n in d.SLOTS),*(p+n-1 for p,n in d.SLOTS)):
            bad=bytearray(self.base)
            bad[offset]^=1
            with self.subTest(offset=hex(offset)),self.assertRaises(ValueError):
                d.edits(bad)
        with self.assertRaises(ValueError):
            d.edits(self.image)
