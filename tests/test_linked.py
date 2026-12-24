"""Check interpreter stack semantics, inherited cursors and the two-speech trial."""
import json
import unittest

from tools import font, linked_check as linked, regression as r, sfc, window_batch, windows as w


class Linked(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.image,cls.info,cls.event = linked.build()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}

    def program(self,*scripts):
        data = bytearray()
        bounds = {}
        for i,script in enumerate(scripts,1):
            start = len(data)
            data.extend(bytes.fromhex(script))
            bounds[i] = start,len(data)
        return w.Program(bytes(data)+self.rom[len(data):],bounds)

    def test_call_and_jump_share_window_but_only_call_resumes(self):
        p = self.program("4D 28 51 00 02 2C","52 32 00 03 54","53")
        starts = p.analyze(1)
        self.assertEqual(starts[5],{(0,w.Window(9,3,3,0,10))})
        self.assertEqual(p.edges,{(1,3,"call",2),(2,7,"jump",3)})
        self.assertEqual(p.after_call,{5})
        self.assertEqual(starts[10],set())
        self.assertEqual(p.returns,{w.State(1).write(w.Window(9,3,3,0,10))})
        with self.assertRaisesRegex(ValueError,"Unresolved"):
            w.flow(p.rom,p.event(1))

    def test_two_destination_pairs_without_an_extra_push(self):
        p = self.program("4D 28 00 02 2C","33 00 01 00 03 00 04 55","51","52 53")
        starts = p.analyze(1)
        self.assertEqual(p.edges,{(1,2,"call",2),(2,8,"jump",3),(2,5,"jump",4)})
        self.assertEqual(starts[4],{(0,w.Window(9,3,1,0,14)),(0,w.Window(9,3,2,0,12))})
        self.assertFalse(starts[12])

    def test_child_changes_preset_and_clears_cursor(self):
        p = self.program("4D 28 51 00 02 2C","4F 40 4F 1B")
        self.assertEqual(p.analyze(1)[5],{(0,w.Window(9,3))})
        self.assertEqual(p.returns,{w.State(3).write(w.Window(9,3))})

    def test_fixed_skip_must_still_land_on_the_same_command(self):
        p = self.program("42 00 51 52 53 54 55 2C 2A")
        ops = p.event(1)
        self.assertEqual(ops[0].successors(),(2,4,6))
        for stop in (4,5):
            item = dict(offset="000002",stop=f"{stop:06X}",payload="50818283")
            with self.assertRaisesRegex(ValueError,"fixed skip"):
                window_batch.assemble(p.rom,ops,[item])
        item = dict(offset="000004",stop="000005",payload="50818283")
        with self.assertRaisesRegex(ValueError,"fixed skip"):
            window_batch.assemble(p.rom,ops,[item])
        item = dict(offset="000006",stop="000007",payload="50818283")
        self.assertEqual(window_batch.assemble(p.rom,ops,[item]),bytes.fromhex("42 00 51 52 53 54 50 81 82 83 2C 2A"))

    def test_unknown_target_and_cycle_fail_closed(self):
        for scripts in (("00 02",),("00 02","4F FF"),("00 02","32 00 01"),("00 01",)):
            with self.subTest(scripts=scripts),self.assertRaises(ValueError):
                self.program(*scripts).analyze(1)

    def test_closed_and_open_entries_propagate_across_multiple_jumps(self):
        p = self.program("4D 28 51 32 00 02","32 00 03","52 2C")
        entries = window_batch.entry_states(p,[3,2,1])
        self.assertEqual(entries[2],entries[3])
        self.assertEqual(len(entries[3]),5)
        self.assertIn((0,w.Window(9,3,1,0,14)),p.analyze(3,initial=entries[3])[9])

    def test_room_switch_can_close_the_inactive_window(self):
        p = w.Program(self.rom,self.bounds)
        starts = p.analyze(0x842,initial={w.State()},follow_exits=True)
        self.assertIn((0,w.Window(9,3)),starts[0x3C1111])
        self.assertIn(w.State(3,1,(None,w.Window(7,1,3,0,10))),p.entries[0xB48])
        self.assertEqual(p.entries[0xB48],p.entries[0xB3A])

    def test_grail_return_cursors(self):
        p = w.Program(self.rom,self.bounds)
        self.assertEqual(p.analyze(0x4E3)[0x3B50B0],
                         {(0,w.Window(9,3,7,2,2)),(0,w.Window(9,3,5,2,6))})
        self.assertIn(0x3B50B0,p.after_call)
        self.assertEqual(set(p.entries),{0x4E3,0x4E4,0x4E5})

    def test_crew_image_and_padding(self):
        pins = json.loads((r.TEST/"linked.json").read_text())
        self.assertEqual(r.sha(self.image),pins["image"])
        self.assertEqual(self.image[0x3CE060:0x3CE0B6],bytes.fromhex(self.event["copy"]))
        self.assertEqual([p["padding"] for p in self.event["passages"]],[7,1])
        self.assertEqual([p["rows"][0]["pixels"] for p in self.event["passages"]],[76,86])
        positions = linked.crew_positions(self.event)
        self.assertEqual((len(positions),positions[:3],positions[-2:]),(30,[0,1,1],[86,86]))
        damaged = dict(self.event,copy=self.event["copy"].replace("4e0150","4e0250",1))
        with self.assertRaisesRegex(ValueError,"padding"):
            linked.crew_positions(damaged)

    def test_transparent_background_keeps_ink_and_outline(self):
        ink = {(4,4)}
        framed = font.tiles(ink,1)
        plain = font.tiles(ink,1,transparent=True)
        self.assertEqual(plain[::2],framed[::2])
        self.assertEqual(plain[8:10],bytes([0x1C,0x08]))
        self.assertNotEqual(framed,plain)
        self.assertEqual(font.tiles(set(),1,transparent=True),bytes(64))


class ReplaySchedule(unittest.TestCase):
    def test_branch_frames_and_long_replays(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        cases = ((dict(branch="raise"),8640,150),(dict(branch="accept"),8300,150),
                 (dict(branch="5"),8240,150),(dict(branch="6"),8240,150),
                 (dict(fixture="english",grant_last=16500),16500,275),
                 (dict(fixture="passages",last=10074,watch_ranges=[(0x100,0x101)]),10074,480))
        for options,frames,seconds in cases:
            with self.subTest(options=options),TemporaryDirectory() as root,patch.object(linked.subprocess,"run") as run:
                run.return_value.returncode = 0
                linked.replay(Path(root),"sample",b"trial",**options)
                command = run.call_args.args[0]
                self.assertEqual(run.call_args.kwargs["env"]["RS_LAST"],str(frames))
                self.assertIn(f"--timeout={seconds}",command)
                self.assertEqual(run.call_args.kwargs["timeout"],seconds+30)
