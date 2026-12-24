"""Inventory-dependent dispatch and window clears in the Tornado scenes."""
import json
import unittest

from tools import grant_check, regression as r, return_check, sfc, windows as w


class Grants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(cls.rom)}

    def test_clear_keeps_closed_slot_closed(self):
        closed = w.State(preset=1)
        clear = w.Op(0,0x4F40)
        self.assertEqual(closed.step(self.rom,clear),closed)
        active = w.State(active=1,windows=(w.Window(9,3),w.Window(14,4,3,2,10,1,variable=True)))
        self.assertEqual(active.step(self.rom,clear),active.write(w.Window(14,4)))

    def test_last_grant(self):
        p = w.Program(self.rom,self.bounds)
        starts = p.analyze(0x853)
        op = p.event(0x853)[0x3C28AC]
        self.assertEqual(op.successors(),(0x3C28AE,0x3C28B0,0x3C28B2))
        self.assertEqual(op.grant_jumps,((0x3C28B0,0x323),))
        self.assertIn((0x853,op.pc,"jump",0x323),p.edges)
        self.assertNotIn(0x3C28B0,starts)
        self.assertTrue(any(win is None for _,win in starts[0x3C28B2]))
        self.assertTrue(any(win is not None for _,win in starts[0x3C28B2]))

    def test_whole_scenes(self):
        p = w.Program(self.rom,self.bounds)
        for n in (0x852,0x853,0x858):
            p.analyze(n)
            a,b = self.bounds[n]
            self.assertEqual(b"".join(op.encode() for op in p.event(n).values()),self.rom[a:b])

    def test_reject_incomplete_and_split_grants(self):
        # Offset four cannot point into an unrecognized inline instruction.
        for raw in ("42 00 51 52 53 54","42 00 3C 00 11 23 2A","42 00 41 00 01 23 2A"):
            data = bytes.fromhex(raw)
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                w.decode(data,0,len(data))

    def test_closed_newline_and_glyph_retry(self):
        state = w.State()
        self.assertEqual(state.step(self.rom,w.Op(0,0x24)),state)
        p = w.Program(self.rom,self.bounds)
        starts = p.analyze(0x859)
        self.assertIn((0,None),starts[0x3C2E0C])
        self.assertIn((1,w.Window(14,4,auto=True)),starts[0x3C2E0D])
        self.assertIn((0x859,0x3C2E06,"jump",0x85A),p.edges)

    def test_grant_jump_does_not_push_a_return(self):
        rom = bytes.fromhex("42 00 00 02 51 52 53 2E 54 2E")
        p = w.Program(rom+self.rom[len(rom):],{1:(0,8),2:(8,10)})
        starts = p.analyze(1)
        self.assertEqual(p.edges,{(1,0,"jump",2)})
        self.assertFalse(starts[2])
        self.assertTrue(starts[4])
        self.assertTrue(starts[6])

    def test_unchanged_inventory_on_failure(self):
        initial = "9001C001F100"+"00"*58
        earned = "9004C00100055003090105010602"+"00"*50
        capped = earned[:26]+"63"+earned[28:]
        trace = [(0,"initial",initial),(1,"earned",earned),(1,"before",capped),(2,"after",capped)]
        grant_check.inventory("capped",trace)
        for change in ("64"+capped[2:],capped[:-2]+"01",earned):
            with self.assertRaises(ValueError):
                grant_check.inventory("capped",trace[:-1]+[(2,"after",change)])
        with self.assertRaises(ValueError):
            grant_check.inventory("kit",trace)

    def test_trial_script_and_draw_budget(self):
        _,image,info,items = grant_check.build()
        expected = json.loads((r.TEST/"grants.json").read_text())
        self.assertEqual(r.sha(image),expected["image"])
        for span,item,blocks,spare in zip(info["ranges"],items,(7,17),(7,6)):
            start,end = (addr-0xC00000 for addr in span)
            payload = image[start:end]
            self.assertEqual(payload,bytes.fromhex(item["payload"]))
            self.assertEqual(payload.count(bytes.fromhex("4E 01 50")),spare)
            self.assertEqual(sum(0x50<=payload[i]<0x60 for i in return_check.dispatches(payload)),blocks)
            self.assertEqual(image[end],0x2C)
