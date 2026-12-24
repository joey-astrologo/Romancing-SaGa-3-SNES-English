"""Pin the combined build, isolated controls, script boundaries and the opening trace."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import batch, brook_build, brook_storage, compatibility, grove_build, grove_preview, latest
from tools import latin, regression as r, relay_build, storage, target_grove


class GroveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = brook_build.build()
        cls.trial = grove_build.build(cls.parent)

    def test_combined(self):
        rom,image,report,_,events,markers = self.trial
        self.assertEqual(r.sha(image),"942a4ab557bc0160935f057bf61a65001eb24cf49d0ed737d73396ee7039cb20")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["grove_parent"],grove_build.BROOK)
        self.assertEqual((report["passages"],report["grove"],len(events),len(markers)),
                         (112,60876,52,1469))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3333,largest=1536,spans=7,directory_slots=21,before_camp=413))
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(rom[a:b],image[a:b])

    def test_graphics_space_and_controls(self):
        safe = brook_storage.candidates(self.parent,grove_build.BROOK)
        self.assertEqual((len(safe),sum(b-a for a,b in safe)),(22,14085))
        for gap,length in self.parent[2]["script_gaps"]:
            start = int(gap,16)
            self.assertFalse(any(a<start+length and b>start for a,b in safe))
        for module in grove_build.MODULES:
            control = grove_build.control(self.parent,self.trial,module)
            self.assertNotEqual(control,self.trial[1])
            for p,blob in module.edits(control):
                self.assertEqual(control[p:p+len(blob)],self.parent[1][p:p+len(blob)])
                self.assertEqual(self.trial[1][p:p+len(blob)],blob)
                if p>=0x100000:
                    self.assertTrue(any(a<=p and p+len(blob)<=b for a,b in safe),hex(p))

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = (Path(tmp)/grove_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"save")
            grove_preview.publish(self.trial)
            patch_data = (Path(tmp)/grove_preview.IPS).read_bytes()
            self.assertEqual(r.sha(patch_data),"ad065007d3204fc87a5d79fb023f61994a12809e4e91b30d703ca1ff560789e2")
            self.assertEqual(latest.apply(self.trial[0],patch_data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"save")

    def test_reply_timing_and_names(self):
        steps = []
        for line in (r.TEST/"grove-reply.tsv").read_text().splitlines():
            frame,pc,code,*rest = line.split()
            steps.append((int(frame),int(pc,16),int(code,16),*rest))
        validate = compatibility.grove_exchange
        seen = self.trial[5]
        draws = validate(steps,seen)
        self.assertEqual(len(draws),77)
        for frame in (6094,6096,6109,6117,6135,6177,6183,6205,6238,6242):
            bad = [(f+int(f==frame),*row) for f,*row in steps]
            with self.subTest(frame=frame),self.assertRaises(ValueError):
                validate(bad,seen)
        with self.assertRaises(ValueError):
            validate(steps,seen-{min(draws)})
        with self.assertRaises(ValueError):
            validate(steps[::-1],seen)

    def test_target_guards(self):
        image = self.parent[1]
        for offset in (0x3d0b80,0x3d1200,target_grove.HOOK,target_grove.CODE,target_grove.DATA):
            bad = bytearray(image)
            bad[offset] ^= 1
            with self.subTest(offset=offset),self.assertRaises(ValueError):
                target_grove.edits(bad)

    def test_target_tiles(self):
        image = self.trial[1]
        start = target_grove.DATA
        for source,text,cells in ((0x3d0b80,"Lobo",2),(0x3d1200,"Faye",3)):
            self.assertEqual(self.parent[1][source:source+8],image[source:source+8])
            width = 16*cells
            half = 2*width+16
            ink = set()
            outline = set()
            for y in range(16):
                for x in range(width):
                    pos = start+(y//8)*half+16+(x//8)*16+2*(y%8)
                    mask = 128>>(x%8)
                    if image[pos]&mask:
                        (outline if image[pos+1]&mask else ink).add((x,y))
            expected,_ = latin.compose(text,batch.FONT)
            self.assertEqual(ink,expected)
            self.assertEqual(outline,{(x+i,y+j) for x,y in expected
                                     for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-expected)
            start += half*2
        self.assertEqual(start,target_grove.DATA+384)

    def test_post_stun_palette(self):
        from tools import grove_effects
        japanese = bytearray(5152)
        japanese[568:576] = bytes.fromhex("ff7f"*4)
        previous = japanese.copy()
        previous[568:576] = bytes.fromhex("0000001eb030b80e")
        for tick in (11095,11096,11097):
            self.assertEqual(grove_effects.reference(tick,japanese,previous),previous)
        for tick in (11094,11098):
            with self.assertRaises(ValueError):
                grove_effects.reference(tick,japanese,previous)
        for pos in (0,567,568,575,576,960,5151):
            broken = previous.copy()
            broken[pos] ^= 1
            with self.assertRaises(ValueError):
                grove_effects.reference(11096,japanese,broken)
