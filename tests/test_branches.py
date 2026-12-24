"""Fixed destinations, inline commands, and the temporary counteroffer cartridge."""
import json
import unittest

from tools import batch, branch_check as check, regression as r, sfc, window_batch, windows as w


class Branches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.image,cls.info,cls.tokens = check.build()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}

    def test_two_commands_in_a_slot(self):
        p = w.Program(self.rom,self.bounds)
        states = p.analyze(0x01E,initial={w.State()})
        ops = p.event(0xB75)
        self.assertEqual(ops[0x3CD871].successors(),(0x3CD874,0x3CD876))
        self.assertEqual(ops[0x3CD874].code,0xEF)
        self.assertEqual(ops[0x3CD875].successors(),())
        self.assertEqual(ops[0x3CD879].successors(),(0x3CD87D,))
        self.assertEqual(states[0x3A0E9F],{(0,w.Window(9,3,c,0,16-2*c)) for c in (5,6,7)})

    def test_last_option_may_start_a_longer_instruction(self):
        for event,pc,code in ((0x48E,0x3B332A,0x36),(0x46B,0x3B251D,0x48),(0x910,0x3C596D,0x2A)):
            ops = w.decode(self.rom,*self.bounds[event])
            menu, = [op for op in ops.values() if op.code==0x2F and pc in op.successors()]
            self.assertEqual(menu.successors()[-1],pc)
            self.assertEqual(ops[pc].code,code)
        self.assertEqual(menu.options,6)

    def test_slot_entered_both_as_a_jump_and_a_call(self):
        # Menu row zero prints two characters and falls into a normal call.
        # Row one sees the very same ID as its immediate jump destination.
        data = bytes.fromhex("25 26 26 27 2F 51 52 00 02 2C 53")
        p = w.Program(data+self.rom[len(data):],{1:(0,10),2:(10,11)})
        starts = p.analyze(1,initial={w.State(1).write(w.Window(9,3))})
        self.assertEqual(p.edges,{(1,4,"jump",2),(1,7,"call",2)})
        self.assertEqual(starts[9],{(0,w.Window(9,3,3,0,10))})
        self.assertEqual(p.exits[2],{w.State(1).write(w.Window(9,3))})

    def test_split_and_missing_destinations(self):
        for raw in ("25 26 26 27 2F 36 00 01 2E","25 26 26 27 2F 51",
                    "33 01 01 51 20 03 2E","33 01 01 4E 01","4F 56 00 01 52"):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                data = bytes.fromhex(raw)
                w.decode(data,0,len(data))

    def test_fixed_entries_cannot_slide_or_switch_to_a_jump(self):
        for head in ("33 00 11","34 00 11","45 00 11","4F 32","4F 21 00 11","4F 56 00 11",
                     "25 26 26 27 2F"):
            data = bytes.fromhex(head+" 51 52 53 54 2C")
            ops = w.decode(data,0,len(data))
            at = len(data)-5
            for payload,end in (("508181",at+2),("5081",at+3),("0001",at+2)):
                edit = dict(offset=f"{at:06X}",stop=f"{end:06X}",payload=payload)
                with self.subTest(head=head,payload=payload),self.assertRaises(ValueError):
                    window_batch.assemble(data,ops,[edit])
            edit = dict(offset=f"{at+2:06X}",stop=f"{at+4:06X}",payload="50808182")
            self.assertEqual(window_batch.assemble(data,ops,[edit]),data[:-3]+bytes.fromhex("50 80 81 82 2C"))

    def test_variable_number_and_item_renderers(self):
        for raw in ("3A 10","3E F3 1C","4F 3D","4F 3E"):
            data = bytes.fromhex("4D 28 "+raw+" 51 2A")
            ops = w.decode(data,0,len(data))
            state, = w.flow(self.rom,ops)[len(data)-2]
            self.assertTrue(state[1].variable)

    def test_counteroffer_is_the_only_edit_in_the_event(self):
        offer = check.Offer
        self.assertEqual(tuple(offer.FONT),tuple(batch.FONT)[:46])
        self.assertEqual(self.info["sha256"],json.loads((r.TEST/"branches.json").read_text())["image"])
        self.assertEqual((self.info["start"],self.info["end"]),("FCE060","FCE175"))
        self.assertEqual(self.image[0x3CE060:0x3CE175],self.rom[offer.START:offer.TEXT]+
                         b"".join(self.tokens)+self.rom[offer.PAUSE:offer.END])
        self.assertEqual(len(self.tokens),14)
        self.assertEqual(self.tokens[-2:],[bytes.fromhex("4E 01 50")]*2)
        self.assertEqual(self.image[0x3CE093:0x3CE096],bytes.fromhex("2F 00 46"))
        self.assertEqual(self.image[0x3CE0E5:0x3CE0E8],bytes.fromhex("2F 00 46"))
