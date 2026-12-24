"""Guard the new war-camp speech and its interaction with later scripts."""
from copy import deepcopy
import unittest

from tools import camp_trial as camp, latest, multibank as mb, regression as r, shop_prompts


class CampTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = shop_prompts.build(weapons=True)
        cls.trial = camp.build(cls.parent)

    def test_trial_and_previous_layout(self):
        rom,image,report,events,rows,markers = self.trial
        self.assertEqual(r.sha(image),"d55c880d3d196892f6b70113886230eee9f042e8bce82c99d9f3479f1312dcd1")
        self.assertEqual(report["menu_parent"],r.sha(self.parent[1]))
        self.assertEqual(report["used"],[7971,8157,7985])
        self.assertEqual(self.parent[2]["used"],[7971,8026,7985])
        self.assertEqual((len(rows),report["passages"],len(markers)),(52,99,1167))
        self.assertEqual(len(report["shifted"]),15)
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        for n,a,b in rows:
            key = f"{n:03X}"
            if key!="852":
                old = self.parent[2]["events"][key]
                pos = int(old["start"],16)-mb.BUS
                self.assertEqual(a-pos,131 if key in report["shifted"] else 0)
                self.assertEqual(image[a:b],self.parent[1][pos:pos+old["size"]])

    def test_page_and_timing(self):
        item,moved,stop = camp.relocated(self.parent,self.trial)
        self.assertEqual(item["line"],61099)
        self.assertEqual([p["pixels"] for p in item["rows"]],[214,201,131])
        self.assertEqual(item["padding"],1)
        self.assertEqual(stop,0xED6970)
        self.assertEqual(moved[("ED6970","69B7")],("ED69F3","6A3A"))
        self.assertEqual(moved[("ED6971","69B7")],("ED69F4","6A3A"))
        self.assertEqual(moved[("ED6973","69B7")],("ED69F6","6A3A"))
        self.assertEqual(moved[("ED7554","75BD")],("ED75D7","7640"))

    def test_reject_missing_clear_and_wrong_window(self):
        for offset in (camp.START-3,camp.STOP,camp.STOP+1,camp.STOP+3):
            rom = bytearray(self.parent[0])
            rom[offset] ^= 1
            with self.assertRaisesRegex(ValueError,"Missing pause"):
                camp.compile_camp(rom,deepcopy(self.parent[3]["852"]))
        event = deepcopy(self.parent[3]["852"])
        next(i for i in event["passages"] if i["line"]==61099)["cursor"] = [0,1]
        with self.assertRaisesRegex(ValueError,"Changed source"):
            camp.compile_camp(self.parent[0],event)

    def test_trace_requires_cursor_and_limit(self):
        original = ("852","24E",248,168,"ED6970","69B7",1)
        translated = ("852","24E",248,168,"ED69F3","6A3A",1)
        moved = {original[4:6]:translated[4:6]}
        camp.compare_traces({1:original},{1:translated},moved)
        for bad in ({}, {1:original},{1:(*translated[:5],"69B7",1)},
                    {1:(*translated[:4],"ED69F4","6A3A",1)},{1:(*translated[:6],0)}):
            with self.assertRaises(ValueError):
                camp.compare_traces({1:original},bad,moved)
