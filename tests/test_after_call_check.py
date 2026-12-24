"""The remaining after-call set and the boundary immediately before the 5F4 reply."""
import json
import unittest

from tools import after_call_check as replay, regression as r, sfc, windows


class AfterCall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.events,cls.images = replay.build()

    def test_one_argument_before_window(self):
        # 4F 08 consumes F0 only. 28 opens slot zero at FB:A515.
        ops = windows.decode(self.rom,0x3BA4D7,0x3BA529)
        self.assertEqual(ops[0x3BA512],windows.Op(0x3BA512,0x4F08,(0xF0,)))
        self.assertEqual(ops[0x3BA515].code,0x28)
        item = self.events["5F4"]["passages"][-1]
        self.assertEqual((item["line"],item["slot"],item["implicit"]),(77735,0,False))
        with self.assertRaises(ValueError):
            windows.decode(b"\x4f\x08",0,2)

    def test_robin_second_use(self):
        a,b = next((a,b) for n,_,a,b in sfc.event_ranges(self.rom) if n==0x637)
        ops = windows.decode(self.rom,a,b)
        self.assertEqual(ops[0x3BBDEE].end,0x3BBDF1)
        self.assertEqual(ops[0x3BBDF1].encode(),b"\x19\x87")
        self.assertEqual(b"".join(o.encode() for o in ops.values()),self.rom[a:b])

    def test_sixteen_new_checks(self):
        refs = json.loads((r.TEST/"after-call.json").read_text())
        self.assertEqual(refs["images"],{key:r.sha(image) for key,image in self.images.items()})
        tested = {int(line) for group in refs["scenes"].values() for line in group}
        previous = {46173,79321,79348,82273}
        exact = {item["line"] for event in self.events.values() if "copy" in event
                 for item in event["passages"] if item.get("after_call") and "extra" not in item}
        self.assertEqual((len(exact),len(tested)),(20,16))
        self.assertEqual(tested,exact-previous)
        self.assertEqual(set(refs["scenes"]),set(replay.LAST))

    def test_reject_wrong_timed_wait_or_close(self):
        rows = [(100,"step",0xB47,0xC00000),(151,"step",0xB47,0xC00002)]
        data = b"\x2b\x18\x2a"
        self.assertEqual(replay.check_exit(rows,data,0xC00000,100,151,"A16"),112)
        for variant in (b"\x2b\x17\x2a",b"\x2b\x18\x2c"):
            with self.assertRaises(ValueError):
                replay.check_exit(rows,variant,0xC00000,100,151,"A16")
        with self.assertRaises(ValueError):
            replay.check_exit(rows[:-1],data,0xC00000,100,151,"A16")
