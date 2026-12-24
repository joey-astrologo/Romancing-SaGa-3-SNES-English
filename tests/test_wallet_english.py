"""Check Rowan payment grammar, placement, neighboring pixels and storage."""
import unittest
from unittest.mock import patch

from tools import hazel_build, reward_rowan, sprite_streams, wallet_english as e


class WalletEnglish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hazel=hazel_build.build()[1]
        cls.parent=reward_rowan.apply(cls.hazel)
        cls.trial=e.apply(cls.parent)
        cls.edits=dict(e.edits(cls.parent))

    def test_isolated_overlay(self):
        self.assertEqual(e.r.sha(self.trial),"1bfce877e44bba53b76859d1af2d672ebdffbcae281a68f6a72ce09ab9c75448")
        self.assertEqual(sum(self.trial)&65535,int.from_bytes(self.trial[0xffde:0xffe0],"little"))
        self.assertEqual((len(self.edits),sum(map(len,self.edits.values()))),(36,1393))
        self.assertEqual(self.edits[0x2cfaa],bytes.fromhex("22 d7 38 fe"))
        self.assertEqual(self.edits[0x2cfbd],bytes.fromhex("22 ca af e6"))
        self.assertEqual(self.parent[0x2f0000:0x300000],self.trial[0x2f0000:0x300000])
        start,end=sprite_streams.TABLE,sprite_streams.END
        self.assertEqual(self.parent[start:end],self.trial[start:end])
        for pc,raw in self.edits.items():
            self.assertTrue(pc+len(raw)<=start or pc>=end)
            if pc>0x2cfbd:
                self.assertEqual(self.parent[pc-1:pc+len(raw)],bytes([255])*(len(raw)+1))
                self.assertEqual(self.trial[pc-1],255)

    def test_source_and_occupancy_guards(self):
        with self.assertRaisesRegex(ValueError,"right-aligned"):
            e.edits(self.hazel)
        data=bytearray(self.parent)
        for pc in (0x2cfaa,0x2cfbd,0x2e1a2,0x2e220,0x3ff761,0x3ff7ea,0x2f9536,0x3d6174,0x2ddd7f,0x2fdef4,
                   0x23f94c,0x23f95c,0x2ff85b,0x16a660,0x3eef5f,0x3eaada):
            data[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                e.sources(data)
            data[pc]^=1
        with patch.object(e.name_entry,"assemble",return_value=e.name_entry.assemble("wallet_english")):
            for pos,raw in self.edits.items():
                if pos<=0x2cfbd:
                    continue
                for pc in (pos-1,pos+len(raw)-1):
                    data[pc]^=1
                    with self.subTest(pc=pc),self.assertRaisesRegex(ValueError,"occupied"):
                        e.edits(data)
                    data[pc]^=1

    def test_strips_and_cpu_reads(self):
        expected=e.w.text_strips(e.MESSAGE,168,0,speech=False)
        for half in range(2):
            spans=e.STRIPS[9*half:9*half+9]
            self.assertEqual(b"".join(self.edits[pc] for pc,_ in spans),expected[half])
        code=b"".join(self.edits[pc] for pc,_ in e.CODE)
        for pc,n in e.STRIPS:
            # LDX source, LDA size minus one and MVN source bank into 7E.
            move=(b"\xa2"+(pc&65535).to_bytes(2,"little")+bytes([0xa9,n-1,0,0x54,0x7e,0xc0+(pc>>16)]))
            self.assertEqual(code.count(move),1)
        for i,caption in enumerate(("aurums,","aurum,")):
            for j,strip in enumerate(e.w.text_strips(caption,48,2,speech=False)):
                shared=(0x16a660,0x3eef5f)[j]
                self.assertEqual(self.trial[shared:shared+64]+self.edits[e.ENDINGS[i*2+j]],strip)

    def test_coverage_and_amount_limits(self):
        self.assertEqual(set(e.CASES),set(e.IRQ))
        self.assertEqual(len(e.CASES),15)
        for key in ("ordinary","full"):
            self.assertEqual([e.CASES[f"{key}-{v}"][1] for v in (1,8,101,1000)],[1,8,101,1000])
        for value in range(1,1001):
            top,bottom=e.rows(value)
            self.assertEqual(top[2][0],"aurum," if value==1 else "aurums,")
            self.assertEqual(bottom,((e.MESSAGE,168,0),))
            self.assertEqual(top[1],(str(value),8*len(str(value)),len(str(value))-1))
        for value in (True,0,-1,1001,1.0,"8"):
            with self.assertRaises(ValueError):
                e.rows(value)
        with self.assertRaises(ValueError):
            e.stages(bytes(2047),76)

    def test_upload_and_pixels(self):
        from PIL import Image
        for amount in (1,8,76,101,1000):
            with self.subTest(amount=amount):
                original=bytes(range(256))*8
                first,last=e.stages(original,amount)
                self.assertEqual(first[1024:],original[1024:])
                self.assertEqual(last[:1024],first[:1024])
                for i,width in enumerate((112+8*len(str(amount)),168)):
                    for y in (0,512):
                        start=1024*i+y
                        self.assertEqual(last[start:start+64],original[start:start+64])
                        end=start+64+2*width
                        self.assertEqual(last[end:start+512],original[end:start+512])
                # Rasterize the tile data independently of the outline algorithm.
                before=Image.new("RGB",(256,224))
                after=before.copy()
                for y in range(32):
                    width=112+8*len(str(amount)) if y<16 else 168
                    for x in range(32,32+width):
                        p=(y//8)*512+(x//8)*16+2*(y%8)
                        bit=128>>(x%8)
                        if last[p]&bit:
                            after.putpixel((x,y+31),(24 if last[p+1]&bit else 222,)*3)
                self.assertGreater(e.overflow_screen(before,after,amount),1000)
                for xy in ((32,31),(32,47),(29,31),(255,223)):
                    other=after.copy()
                    other.putpixel(xy,(24,)*3 if other.getpixel(xy)!=(24,)*3 else (222,)*3)
                    with self.assertRaisesRegex(ValueError,"overflow"):
                        e.overflow_screen(before,other,amount)
