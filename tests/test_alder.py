"""Integrated cartridge, two independent live-name returns and private export."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import alder_build, alder_expansion as x, alder_preview as preview
from tools import brook_storage, camp_alder, digits_alder, latest, regression as r, script_progress, spruce_build


class Alder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=spruce_build.build()
        cls.trial=alder_build.build(cls.parent)
        cls.cart,cls.spans,cls.moved=x.relocate(cls.trial)

    def test_build_and_source_review(self):
        rom,image,report,events,spans,bits=self.trial
        self.assertEqual(r.sha(image),x.PARENT)
        self.assertEqual(len(image),len(rom))
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual((len(spans),report["passages"],len(bits)),(53,121,1654))
        self.assertEqual(report["script_gaps"][-1],("2F892C",1236))
        self.assertEqual(sum(n for _,n in report["script_gaps"]),2483)
        lines=script_progress.translated(self.trial)
        self.assertEqual({line for line,key in lines.items() if key==0x854},{61311,61327,61343,61350})
        self.assertEqual(r.sha(digits_alder.control(self.parent,self.trial)),report["alder_hp_parent"])
        with self.assertRaisesRegex(ValueError,"Expected Spruce"):
            alder_build.build(self.trial)

    def test_patch_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(latest,"DEST",Path(temp)):
            path=latest.DEST/preview.ROM
            save=path.with_suffix(".srm")
            save.write_bytes(b"test save")
            preview.publish(self.trial)
            patch_data=(latest.DEST/preview.IPS).read_bytes()
            self.assertEqual(r.sha(patch_data),"78878026d4f10891b7eace2b400ea062e74fc1f3f4ab25d03c30925b1d2176af")
            self.assertEqual(latest.apply(self.trial[0],patch_data),path.read_bytes())
            self.assertEqual(path.read_bytes(),self.trial[1])
            self.assertEqual(save.read_bytes(),b"test save")

    def test_storage_guards(self):
        for pos,message in ((0x2f88b7,"854"),(0x2f892b,"854"),(0x3ddfa0,"startup"),
                            (0x23ffc0,"startup"),(0x3ff760,"startup")):
            data=bytearray(self.trial[1])
            data[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,message):
                brook_storage.verify(Path("."),self.parent,(None,data,*self.trial[2:]),brook_storage.SPRUCE)

    def test_expanded_names(self):
        self.assertEqual(r.sha(self.cart),"9338f655ec800e8c4f68edc81f4760e3e49be5313ff38425b4473f882a40b654")
        self.assertEqual((len(self.spans),len(self.moved)),(47,1551))
        self.assertNotIn(0x854,self.spans)
        self.assertEqual(self.cart[0x2f8800:0x2f8e00],self.trial[1][0x2f8800:0x2f8e00])
        self.assertEqual(len({m for m in self.trial[5] if 0xef8800<m<=0xef8e00}),39)
        guard,moved=camp_alder.assemble(0xef88ac,0xef892c,expanded=True)
        self.assertEqual(self.cart[0x450000:0x450000+len(guard)],guard)
        for pos,code in moved:
            self.assertEqual(self.cart[pos:pos+len(code)],code)

    def test_external_return_guard(self):
        code,split=camp_alder.assemble(0xef88ac,0xef892c)
        for pos,blob in split:
            mutated=bytearray(self.trial[1])
            mutated[pos+len(blob)-1]^=1
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,"live name branch"):
                x.redirect(mutated,code,self.trial)
        with self.assertRaisesRegex(ValueError,"main name routine"):
            x.redirect(bytearray(self.trial[1]),code[1:],self.trial)

    def test_castle_refreshes(self):
        from PIL import Image,ImageChops
        # The reference files belong to existing private Birch recordings.
        paths=[r.WORK/"birch1"/version/"menus6E6/reply.png" for version in ("boss","video/trial")]
        self.assertCountEqual([r.sha(path.read_bytes()) for path in paths],preview.CASTLE_FRAMES)
        with Image.open(paths[0]) as a,Image.open(paths[1]) as b:
            diff=ImageChops.difference(a.convert("RGB"),b.convert("RGB"))
        self.assertEqual(diff.getbbox(),(85,84,91,91))
        self.assertEqual(sum(any(px) for px in diff.getdata()),15)

    def test_skill_watch(self):
        from tools import compatibility as co
        # The watched part of the spell/skill renderer starts at glyph 44.
        reads=[f"12460 read {address+d:06X} E169A2 69A2 0 0"
               for address in (0xEDDD80,0xEDE0C0,0xEDE3C0,0xEDDF40)
               for y in range(1,15) for d in (4*y+2,4*y+3)]
        def watch(rows,image=self.trial[1]):
            return co.alder_award(["before",*rows,"after"],image)
        self.assertEqual(watch(reads),["before","after"])
        for rows in (reads[:-1],reads+[reads[-1]],reads[::-1],reads[:4]+["other"]+reads[4:],
                     [reads[0].replace("E169A2","E169A1"),*reads[1:]]):
            with self.assertRaisesRegex(ValueError,"growth trace"):
                watch(rows)
        bad=bytearray(self.trial[1])
        bad[0x2DDD86]^=1
        with self.assertRaisesRegex(ValueError,"skill mask"):
            watch(reads,bad)

    def test_wait_722(self):
        for build,expected in ((self.parent,8994),(self.trial,9120)):
            self.assertEqual(dict(x.exp.mc.routes(build[2]))["passages722"]["last"],expected)
        self.assertEqual(x.exp.limits_for(x.layout_for(self.trial))["passages722"],(9120,8))
