"""The blackout, the short shout, and the indirect glyph in the rescue scripts."""
import unittest

from tools import regression as r, sfc, windows as w


class Rescue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}

    def test_transition_leaves_jump_intact(self):
        for n,target in ((0x4AB,0x4AD),(0x4AC,0x4AE)):
            a,b = self.bounds[n]
            ops = w.decode(self.rom,a,b)
            self.assertEqual(ops[b-5],w.Op(b-5,0x4F4B))
            self.assertEqual(ops[b-3],w.Op(b-3,0x32,(target,)))
            self.assertEqual(b"".join(op.encode() for op in ops.values()),self.rom[a:b])
            state = w.State(1,1,(w.Window(14,4),w.Window(9,3,4,1,8)))
            self.assertEqual(state.step(self.rom,ops[b-5]),state)

    def test_indirect_glyph(self):
        for pc in (0x3B3348,0x3B40B0):
            ops = w.decode(self.rom,pc,pc+5)
            self.assertEqual(ops[pc].args,(0xF300,))
            self.assertEqual(ops[pc].end,pc+4)
            self.assertTrue(ops[pc].speech)
            states = w.flow(self.rom,ops,initial={w.State(1)})
            self.assertEqual(states[pc+4],{(1,w.Window(9,3,auto=True,variable=v)) for v in (True,False)})
        for data in (b"\x4f\x2a",b"\x4f\x2a\x00",b"\x4e\x02\x4f\x2a\x00\xf3"):
            with self.assertRaises(ValueError):
                w.decode(data,0,len(data))

    def test_both_exits_and_nested_call(self):
        program = w.Program(self.rom,self.bounds)
        program.analyze(0x4AB)
        self.assertEqual(set(program.exits),{0x4AC,0x4AD})
        self.assertEqual(set(program.entries),{0x4AB,0x4B0,0x4B1})
        self.assertEqual(program.starts[0x3B3B34],{(0,w.Window(7,1))})
        self.assertTrue(all(win.variable for _,win in program.starts[0x3B3C80]))
        program.analyze(0x4AC)
        self.assertEqual(set(program.exits),{0x4AE})


class RescueCartridges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools import rescue_check
        cls.rom,cls.trials = rescue_check.build()

    def test_measured_pages_and_image_hashes(self):
        import json
        pins = json.loads((r.TEST/"rescue.json").read_text())
        for case,expected in (("rescue",[(47547,9,3),(47564,7,1)]),
                              ("trio",[(47883,9,3),(47909,9,3),(47961,9,3)])):
            image,info,event = self.trials[case]
            self.assertEqual(r.sha(image),pins[case])
            items = [p for p in event["passages"] if "payload" in p]
            self.assertEqual([(p["line"],p["width"],p["height"]) for p in items],expected)
            self.assertEqual(len(info["ranges"]),len(items))
            end = int(info["end"],16)-0xC00000
            target = "AD" if case=="rescue" else "AE"
            self.assertEqual(image[end-5:end],bytes.fromhex("4F 4B 32 04 "+target))

    def test_shout_keeps_wait_and_other_speaker(self):
        image,info,_ = self.trials["rescue"]
        start,end = [x-0xC00000 for x in info["ranges"][1]]
        self.assertEqual(image[start-11:start],self.rom[0x3B3B29:0x3B3B34])
        self.assertEqual(image[end:end+4],bytes.fromhex("2B 20 2A 2A"))
        self.assertEqual(image[start:end].count(bytes.fromhex("4E 01 50")),3)
