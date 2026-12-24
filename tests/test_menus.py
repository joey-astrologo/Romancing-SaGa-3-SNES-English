"""Menus with a queued action, a shared opener or a shared result."""
import json
import unittest

from tools import menu_check, regression as r, sfc, window_batch, windows as w


class Menus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}

    def test_action_tables(self):
        for n,pc,targets in ((0x478,0x3B2978,(0x479,0x47A)),(0x528,0x3B640D,(0x529,0x4D4D))):
            p = w.Program(self.rom,self.bounds)
            starts = p.analyze(n)
            op = p.event(n)[pc]
            self.assertEqual((op.code,op.options,op.args),(0x30,2,targets))
            self.assertEqual(op.successors(),(pc+5,))
            self.assertTrue(starts[pc+5])
            self.assertEqual({to for src,addr,kind,to in p.edges if addr==pc and kind=="call"},
                             {t for t in targets if t<0xC00})
            self.assertEqual(op.encode(),self.rom[pc:pc+5])

    def test_inherited_choice_tables(self):
        p = w.Program(self.rom,self.bounds)
        for n,pc,count in ((0x033,0x3A14C5,3),(0xAAE,0x3CA67F,4),(0xAAC,0x3CA5DD,4)):
            op = p.event(n)[pc]
            self.assertEqual((op.code,op.options),(0x2F,count))
        self.assertEqual(p.event(0x447)[0x3B1D84].code,0x31)
        self.assertEqual(p.event(0x95F)[0x3C7071].code,0x27)
        for n in (0x033,0x447,0x478,0x528,0x95F,0xAAE,0xAAC):
            a,b = self.bounds[n]
            self.assertEqual(b"".join(op.encode() for op in p.event(n).values()),self.rom[a:b])

    def test_invalid_menus(self):
        for raw in ("25 26 26 27 30 04 79","25 26 27 30 12 34","25 26 30 04 79",
                    "25 26 31","25 26 31 2A 2A","25 26 27 26 2F 2E 2E"):
            data = bytes.fromhex(raw)
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                w.decode(data,0,len(data))
        for n in w.MENU_PARENTS:
            with self.subTest(n=n),self.assertRaises(ValueError):
                w.decode(self.rom,*self.bounds[n])

    def test_menu_entries_have_parent_window(self):
        p = w.Program(self.rom,self.bounds)
        entries = window_batch.entry_states(p,w.MENU_PARENTS)
        for n in w.MENU_PARENTS:
            self.assertEqual({(s.active,s.current.width,s.current.height) for s in entries[n]},
                             {(1,9,3)} if n==0x033 else {(0,14,4)})

    def test_menu_trials(self):
        rom,trials = menu_check.build()
        pins = json.loads((r.TEST/"menus.json").read_text())
        self.assertEqual(rom,self.rom)
        self.assertEqual({key:r.sha(trial[0]) for key,trial in trials.items()},pins["images"])
        for key,(image,info,items) in trials.items():
            self.assertEqual(len(info["ranges"]),4)
            for i,(start,stop) in enumerate(info["ranges"]):
                pos = start-0xC00000
                end = stop-0xC00000
                self.assertEqual(image[pos-1],0x26)
                self.assertEqual(image[end],0x24 if i<3 else 0x27)
                self.assertEqual(image[pos:end],bytes.fromhex(items[i]["payload"]))
