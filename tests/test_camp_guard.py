"""Check the mixed English and native call in the war camp."""
from copy import deepcopy
import unittest

from tools import camp_guard as guard, command_preview, latest, multibank as mb, regression as r


class CampGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = command_preview.builds()[1]
        cls.original = deepcopy(cls.parent[2:4])
        cls.trial = guard.build(cls.parent)

    def test_image_and_parent(self):
        rom,image,report,events,rows,markers = self.trial
        self.assertEqual(self.original,self.parent[2:4])
        self.assertEqual(report["guard_parent"],r.sha(self.parent[1]))
        self.assertEqual(r.sha(image),"36df608458bf29f1b53d8a4866f23a051c7088163a8ee0a2316b6b8450945c2d")
        self.assertEqual(report["used"],[7971,8157,8011])
        self.assertEqual((len(rows),len(markers),report["passages"]),(52,1174,100))
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(image[guard.HOOK:guard.HOOK+5],bytes.fromhex("5c80ceedea"))
        self.assertEqual(events["853"]["live"]["resume"],"EF7489")
        self.assertEqual(image[0x2F7487:0x2F748A],bytes.fromhex("4a0624"))
        self.assertEqual(len(guard.top_ink()),705)

    def test_relocated_bytes_and_marker_bits(self):
        _,image,report,events,rows,markers = self.trial
        previous = self.parent[1]
        moved = report["guard_shifted"]
        self.assertEqual(len(moved),9)
        for n,a,b in rows:
            key = f"{n:03X}"
            old = self.parent[2]["events"][key]
            start,end = (int(old[k],16)-mb.BUS for k in ("start","end"))
            self.assertEqual(a-start,26 if key in moved else 0)
            if key=="853":
                self.assertEqual(image[a:guard.FIRST],previous[start:guard.FIRST])
                self.assertEqual(image[guard.STOP+26:b],previous[guard.STOP:end])
            else:
                self.assertEqual(image[a:b],previous[start:end])
        expected = {p+26 if 0xEF7488<p<=0xEF8000 else p for p in self.parent[5]}
        expected.update({0xEF0000+k for k in (0x7480,0x7484,0x748B,0x748F,0x7494,0x7499,0x749F)})
        self.assertEqual(markers,expected)
        self.assertEqual(image[mb.BITMAP:mb.TABLE],mb.bitmap(expected))

    def test_mixed_cursor_map(self):
        original = guard.camp.compatibility.cursor_map(self.parent)
        updated = guard.cursor_map(self.trial)
        old,new = original.pop("853"),updated.pop("853")
        self.assertEqual(original.keys(),updated.keys())
        for event,entries in original.items():
            shift = 26 if event in self.trial[2]["guard_shifted"] else 0
            self.assertEqual(updated[event],{k:v+shift for k,v in entries.items()})
        self.assertEqual(max(new.values()),0xEF761D)
        for key,value in old.items():
            if value==0xEF747F:
                self.assertEqual(new[key],0xEF7487)
            elif 0xEF747F<value<0xEF7488:
                self.assertNotIn(key,new)
            else:
                self.assertEqual(new[key],value+26*(value>=0xEF7488))

    def test_reject_changed_script_and_hook(self):
        rom,base,report,*_ = self.parent
        for at in (guard.FIRST,guard.FIRST+1,guard.STOP,guard.HOOK):
            altered = bytearray(base)
            altered[at] ^= 1
            with self.assertRaisesRegex(ValueError,"Unexpected camp|Changed existing"):
                guard.speech(rom,altered,report)

    def test_name_requires_exact_depth_and_saved_return(self):
        name = "A4978798D9000000"
        saved = "EF7489 761D"
        trace = [(14025,"lookup","07 8791A99650505050"),
                 (14026,"buffer",f"7ED56D D570 02 {saved} {name}"),
                 (14026,"restored","07 8791A99650505050")]
        trace.extend((14026+i,"bold",f"{0x7ED56E+i:06X} D570 02 {saved} {name}") for i in range(3))
        trace.append((14030,"resumed",f"{saved} 01 {saved} {name}"))
        guard.verify_name_log(trace,"default",True)
        t,_,v = trace[3]
        for k,w in (("native",v),("bold",v.replace("02 ","01 ")),("bold",v.replace("7489","7488")),
                    ("bold",v.replace("8798","8898"))):
            with self.assertRaises(ValueError):
                guard.verify_name_log(trace[:3]+[(t,k,w)]+trace[4:],"default",True)


if __name__=="__main__":
    unittest.main()
