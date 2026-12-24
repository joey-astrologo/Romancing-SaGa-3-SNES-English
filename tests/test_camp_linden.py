"""Supplies, timing and nested Monika lookup in the war camp."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import aspen_build, camp_linden as camp, latest, regression as r


class CampLinden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = aspen_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"3401d27cc73502f21621942541d0227ae082439c969eaa618d1902f1f6fe4724")
        self.assertEqual(report["linden_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,117,1615))
        self.assertEqual(report["used"],[8037,8179,8083])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":362})
        self.assertEqual([n for _,n in report["script_gaps"]],[155,13,109,11,959,1536])
        self.assertEqual(report["directory"]["lookups"],3072)
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        normal,extra = camp.nxt.bitmaps(bits)
        self.assertEqual(image[camp.mb.BITMAP:camp.mb.BITMAP+len(normal)],normal)
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+len(extra)],extra)
        self.assertEqual(events["852"],self.parent[3]["852"])

    def test_shift(self):
        _,image,report,events,rows,_ = self.trial
        self.assertEqual(report["linden_shifted"],"637 859 AF5 561 8F1 0E7 6E7 4A0 5F4".split())
        for (n,a,b),(m,x,y) in zip(self.parent[4],rows):
            self.assertEqual(n,m)
            if n==0x853:
                self.assertEqual((x,y),(0x2F7414,0x2F7665))
                self.assertEqual(image[x:y],bytes.fromhex(events["853"]["copy"]))
                self.assertEqual(image[x:camp.FIRST],self.parent[1][a:camp.FIRST])
                self.assertEqual(image[0x2F74C4:y],self.parent[1][camp.STOP:b])
            else:
                d = 72 if f"{n:03X}" in report["linden_shifted"] else 0
                self.assertEqual((x,y),(a+d,b+d))
                self.assertEqual(image[x:y],self.parent[1][a:b])

    def test_dispatches(self):
        _,image,_,events,_,bits = self.trial
        body = image[camp.FIRST:0x2F74C4]
        self.assertEqual(body,bytes.fromhex(events["853"]["supplies"]["body"]))
        self.assertTrue(body.endswith(camp.prev.SKIP*11))
        self.assertEqual(len(camp.positions()),27)
        self.assertEqual([pc+1 in bits for pc in camp.positions()],[True]*8+[False]+[True]*7+[False]*11)
        mapping = camp.cursor_map(self.trial)["853"]
        self.assertEqual([mapping[k] for k in sorted(mapping) if 0xFC28B6<=k<0xFC28D8],camp.positions())
        self.assertEqual([mapping[k] for k in (0xFC28D8,0xFC28D9,0xFC28DB)],[0xEF74C4,0xEF74C5,0xEF74CF])
        self.assertEqual(max(mapping.values()),0xEF7665)
        pairs = camp.field_mapping(self.parent,self.trial)
        self.assertEqual(pairs["EF747C","761D"],("EF74C4","7665"))
        self.assertEqual(pairs["EF7487","761D"],("EF74CF","7665"))
        self.assertEqual(pairs["EF74EB","761D"],("EF7533","7665"))

    def test_nested_name(self):
        _,image,_,events,*_ = self.trial
        self.assertEqual(image[0x2F74CF:0x2F74D1],bytes.fromhex("4a06"))
        self.assertEqual(events["853"]["live"]["resume"],"EF74D1")
        code = image[camp.guard.CODE:camp.guard.CODE+109]
        self.assertEqual(code,camp.guard.assemble(0xEF74D1,0x2F7665))
        self.assertEqual(r.sha(code),"cb217128725d772cb99a9d3a33905217626cb47e7861ec3f4bb5f04cce6704c9")
        with self.assertRaises(ValueError):
            camp.normalize([(14026,"buffer","7ED56D D570 02 EF7489 761D")],True)

    def test_changed_source(self):
        for pos in (camp.FIRST,camp.STOP,camp.LAST,camp.guard.CODE,camp.NAME-camp.mb.BUS):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_name_fixture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for key,name in camp.guard.CASES.items():
                for label,cart,pc,wait in (("base",self.parent,"EF7487","EF74EB"),("trial",self.trial,"EF74CF","EF7533")):
                    camp.replay(Path(tmp),key+"-"+label,cart,label=="trial")
                    env = runner.call_args.kwargs["env"]
                    self.assertEqual((env["RS_GUARD_PC"],env["RS_GUARD_WAIT"]),(pc,wait))
                    self.assertEqual(env["RS_GUARD_NAME"],name+"50"*(8-len(name)//2) if name else "")
                    self.assertEqual(env["RS_RETURN"],"852")

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in ("julian","julian-late",*camp.guard.CASES):
                for suffix in ("-base","" if key.startswith("julian") else "-trial"):
                    folder = root/(key+suffix)
                    folder.mkdir()
                    for name in ("supplies","61192") if key.startswith("julian") else ("page28","page29"):
                        (folder/(name+".png")).write_bytes((key+name).encode())
            camp.gallery(root)
            html = (root/"camp-linden-review.html").read_text()
            for label in ("Aspen","Linden"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),7)
            self.assertEqual(html.count("data:image/png;base64,"),14)


if __name__=="__main__":
    unittest.main()
