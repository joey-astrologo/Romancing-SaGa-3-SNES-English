"""Independent dispatch, timer and post-fetch address checks for the 98 translations."""
from contextlib import closing
import sqlite3
import unittest

from tools import dialogue_timing as timing, multibank, regression as r, relocation
from tools import return_check, sfc, window_batch, windows


class Timing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {f"{n:03X}":(a,b) for n,_,a,b in sfc.event_ranges(cls.rom)}
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.events = window_batch.scan(db,cls.rom)["events"]
        cls.report = timing.audit(cls.rom,cls.events)
        cls.copies,cls.starts,_ = multibank.pack(cls.events)

    def test_all_dispatches_and_waits(self):
        self.assertEqual(self.report["totals"],dict(
            original=1309,steps=1413,blocks=1131,breaks=50,padding=232,masks=4093,
            shifts=409872,implicit=19,after_call=28,events=48,passages=98,script_bytes=23982,
            selector_bytes=336,span_bytes=392))
        self.assertEqual(self.report["exits"],{"input":82,"timed":14,"timed + input":2})
        lines = self.report["passages"]
        changes = {p["line"]:p["en_wait"] for p in lines if p["en_wait"]!=p["jp_wait"]}
        self.assertEqual(changes,{47074:31,59437:29,32449:26})
        self.assertTrue(all(p["delta"]==0 for p in lines if p["jp_wait"]))
        delays = [p["delta"] for p in lines if p["delta"]]
        self.assertEqual((len(delays),min(delays),max(delays),sum(delays)),(26,1,7,84))
        self.assertEqual({p["line"] for p in lines if p["peak_masks"]==6},{48595,58455,60434})

    def test_changed_timer_and_padding(self):
        event = self.events["847"]
        item = next(p for p in event["passages"] if p["line"]==59437)
        ops = windows.decode(self.rom,*self.bounds["847"])
        blob = bytearray(self.copies["847"])
        wait = item["relative"]+len(bytes.fromhex(item["payload"]))
        with self.assertRaisesRegex(ValueError,"drawing count"):
            timing.measure(self.rom,ops,blob,dict(item,padding=0))
        blob[wait+1] += 1
        with self.assertRaisesRegex(ValueError,"timed close"):
            timing.measure(self.rom,ops,blob,dict(item,wait=blob[wait+1]))

    def test_mask_work_and_rejected_encodings(self):
        # Marker 52 starts two pixels to the left, and shifts twice per scanline.
        self.assertEqual(timing.draws(bytes.fromhex("52 80 4E 01 50")),([(0,1,32)],0,1))
        for raw in ("50","50 FF","4E 00 50","50 80 4E 01 50 24","50 80 2B 20","4E 01 50"):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                timing.draws(bytes.fromhex(raw))

    def test_all_markers_and_no_false_positives(self):
        markers = set()
        for key,start in self.starts.items():
            for item in self.events[key]["passages"]:
                if "payload" not in item:
                    continue
                payload = bytes.fromhex(item["payload"])
                for i in return_check.dispatches(payload):
                    if 0x50<=payload[i]<=0x5F:
                        markers.add(relocation.BUS+start+item["relative"]+i+1)
        pools = multibank.POOLS
        bits = multibank.bitmap(markers)
        self.assertEqual(timing.validate_markers(self.events,self.starts,pools,bits),
                         {"E1":426,"ED":365,"EF":340})
        for changed in (multibank.bitmap(markers-{min(markers)}),bits[:-1]+b"\x80"):
            with self.assertRaisesRegex(ValueError,"Marker mismatch"):
                timing.validate_markers(self.events,self.starts,pools,changed)
        with self.assertRaisesRegex(ValueError,"bank order"):
            timing.validate_markers(self.events,self.starts,pools[::-1],bits)

    def test_wrapped_and_overlapping_script_addresses(self):
        first,second,*_ = self.starts
        a = self.starts[first]
        with self.assertRaisesRegex(ValueError,"overlaps a reserved"):
            timing.validate_layout(self.events,self.starts,[(a-1,a+1)])
        with self.assertRaisesRegex(ValueError,"Overlapping scripts"):
            timing.validate_layout(self.events,{**self.starts,second:a})
        with self.assertRaisesRegex(ValueError,"wraps"):
            timing.validate_layout(self.events,{**self.starts,first:0x10000-len(self.copies[first])})

    def test_all_direct_links_cross_banks(self):
        links = self.report["links"]
        self.assertEqual(len(links),6)
        self.assertEqual({(e["source"],e["target"],e["kind"]) for e in links},
                         {("4AB","4AC","jump"),("54E","554","jump"),("852","853","call"),
                          ("859","85A","jump"),("859","85A","call")})
        for e in links:
            self.assertNotEqual(self.starts[e["source"]]>>16,self.starts[e["target"]]>>16)
