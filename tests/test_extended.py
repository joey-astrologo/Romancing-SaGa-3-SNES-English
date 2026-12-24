"""Storage, the B60 addition and indexed name expansion."""
import json
import unittest

from tools import extended_check as replay, regression as r, sfc, windows as w


class Extended(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(cls.rom)}

    def test_commands_and_following_bytes(self):
        p = w.Program(self.rom,self.bounds)
        for n,pc,code,args,next_code in ((0x40D,0x3B0C3D,0x4F26,(),0x48),
                                         (0xB60,0x3CD41D,0x4F38,(),0x41),
                                         (0x8CF,0x3C5079,0x4F2F,(0,),0x2C)):
            with self.subTest(n=n):
                ops = p.event(n)
                self.assertEqual(ops[pc],w.Op(pc,code,args))
                self.assertEqual(ops[ops[pc].end].code,next_code)
                self.assertEqual(ops[pc].speech,code==0x4F2F)
                a,b = self.bounds[n]
                self.assertEqual(b"".join(i.encode() for i in ops.values()),self.rom[a:b])

    def test_nested_path(self):
        p = w.Program(self.rom,self.bounds)
        p.analyze(0x412)
        self.assertIn((0x412,0x3B0E26,"call",0xB59),p.edges)
        self.assertIn((0xB59,0x3CCCFB,"jump",0xB60),p.edges)
        self.assertTrue(p.starts[0x3CD41D])

    def test_name_can_be_empty_or_variable(self):
        data = bytes.fromhex("4F 2F 13 2C")
        ops = w.decode(data,0,len(data))
        self.assertEqual(ops[0].args,(0x13,))
        starts = w.flow(self.rom,ops,initial={w.State(1)})
        self.assertEqual(starts[3],{(0,None),(1,w.Window(9,3,auto=True,variable=True))})
        for raw in ("4F 2F","4E 02 4F 2F 13"):
            data = bytes.fromhex(raw)
            with self.assertRaises(ValueError):
                w.decode(data,0,len(data))

    def test_protected_gear_and_stack_limit(self):
        before = bytearray(329)
        before[:15] = bytes.fromhex("01 70 14 00 05 A9 FF 71 14 70 03 14 02 F1 00")
        before[73+0x14] = 98
        after = bytearray(before)
        after[1:13] = bytes.fromhex("70 FF FF FF FF FF 71 FF FF 00 FF 00")
        for item,count in ((0,1),(5,1),(0x14,99),(0x70,3),(0xA9,1)):
            after[73+item] = count
        replay.check_storage(before,after,True)
        for index in (1,7,9,11,73+0x14,73+0x70,328):
            damaged = bytearray(after)
            damaged[index] ^= 1
            with self.subTest(index=index),self.assertRaises(ValueError):
                replay.check_storage(before,damaged,True)

    def test_carry_across_words(self):
        trace = [(13391,"sum","FFFF0000 40420F00"),(13392,"total","3F421000")]
        rows = [(13391,"step",0xB68,0xFCD41D,0xD48B,0),
                (13391,"observe",0xB68,0xFCD41E,0xD48B,0),
                (13392,"step",0xB68,0xFCD41F,0xD48B,0)]
        replay.check_sum("carry",trace,rows)
        with self.assertRaisesRegex(ValueError,"sum"):
            replay.check_sum("carry",trace[:1]+[(13392,"total","3F420F00")],rows)

    def test_empty_name_no_stale_glyph(self):
        trace = [(10248,"name","07 07 5091A99620E05455"),(10250,"buffer","238220B7AE000000")]
        pop = (10249,"pop",0x8E8,0x7ED56D,0xD56D,1,0xFC507C,0x50A4)
        pause = (10250,"step",0x8E8,0xFC507C,0x50A4,0,0,0,1,64,1,0x309,0x200,0)
        replay.check_name(self.rom,"empty",trace,[pop,pause])
        with self.assertRaisesRegex(ValueError,"dispatches"):
            replay.check_name(self.rom,"empty",trace,[pop,pop,pause])

    def test_images_and_original_speaker_switches(self):
        _,trials = replay.build()
        pins = json.loads((r.TEST/"extended.json").read_text())
        self.assertEqual({f"{n:03X}":r.sha(image) for n,(image,_,_) in trials.items()},pins["images"])
        image,info,items = trials[0x8CF]
        self.assertEqual([i["line"] for i in items],[17854,17868])
        self.assertEqual([i["padding"] for i in items],[6,2])
        self.assertEqual([row["pixels"] for i in items for row in i["rows"]],[86,88,89])
        for _,end in info["ranges"]:
            offset = end-0xC00000
            self.assertEqual(image[offset:offset+2],b"\x2c\x28")
