"""Nested Thomas and Podorui calls, 853 storage and unchanged branch mechanics."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import alder_build, camp_hazel as camp, latest, regression as r


class CampHazel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = alder_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_layout(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"34810d83078b59011128d95f10b551b64f1b776279f5a76128676a516bea8974")
        self.assertEqual(report["hazel_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(53,124,1704))
        self.assertEqual(report["scripts"],self.parent[2]["scripts"]+191)
        self.assertEqual(report["used"],[8037,8179,8160])
        self.assertEqual(report["overflow_used"],[1525,65,414])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":451})
        self.assertEqual(report["script_gaps"],[("217F65",155),("2D7FF3",13),("2F7FE0",32),
                                                ("21AFF5",11),("2D5C00",959),("2F899E",674)])
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(image[camp.START:camp.NEW_END],bytes.fromhex(events["853"]["copy"]))
        self.assertEqual(image[camp.START:0x2F759C],self.parent[1][camp.START:0x2F759C])
        self.assertEqual(image[0x2F76C8:camp.NEW_END],self.parent[1][0x2F7609:camp.END])

    def test_relocation_and_markers(self):
        rom,image,report,events,rows,bits = self.trial
        mb = camp.mb
        self.assertEqual(camp.selector.verify(rom,image,rows,table=mb.TABLE),
                         dict(address="EDFC00",size=371,entries=53,lookups=3072,unchanged=3019))
        self.assertEqual(image[mb.INDEX:mb.INDEX+384],mb.index_rows(rows))
        normal,extra = camp.nxt.bitmaps(bits)
        self.assertEqual(image[mb.BITMAP:mb.TABLE],normal)
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+512],extra)
        self.assertEqual(sum(0xEF8800<pc<=0xEF8E00 for pc in bits),48)
        self.assertEqual(sum(0xEF892C<pc<=0xEF899E for pc in bits),9)
        self.assertEqual(report["events"]["5F4"],dict(start="EF892C",end="EF899E",size=114))
        moved = {}
        for (old,start,stop),(n,a,b) in zip(self.parent[4],rows):
            self.assertEqual(old,n)
            if n!=0x853:
                self.assertEqual(image[a:b],self.parent[1][start:stop])
                if a!=start:
                    moved[n] = a-start
        self.assertEqual(moved.pop(0x5F4),camp.DEST-camp.LAST)
        self.assertEqual(len(moved),8)
        self.assertEqual(set(moved.values()),{191})

    def test_cursors_and_live_names(self):
        rom,image,report,events,*_ = self.trial
        old = camp.alder.cursor_map(self.parent)
        new = camp.cursor_map(self.trial)
        self.assertEqual({k:set(v) for k,v in old.items()},{k:set(v) for k,v in new.items()})
        self.assertEqual(new["854"],old["854"])
        self.assertEqual(new["852"],old["852"])
        self.assertEqual(new["5F4"],{k:v+camp.DEST-camp.LAST for k,v in old["5F4"].items()})
        self.assertEqual(len(new["853"]),217)
        self.assertEqual(max(new["853"].values()),0xEF7724)
        for pc,expected,op in ((0xFC2975,0xEF75CA,"4A03"),(0xFC2995,0xEF7619,"3B0B"),(0xFC29D1,0xEF76C3,"4A03")):
            self.assertEqual(new["853"][pc],expected)
            self.assertEqual(image[expected-camp.mb.BUS:expected-camp.mb.BUS+2],bytes.fromhex(op))
        self.assertEqual(events["853"]["hazel"]["lines"],[61239,61252,61274])

    def test_timing_and_spacing(self):
        _,image,_,events,*_ = self.trial
        edits = camp.parts(self.parent[1])
        durations = [len(list(camp.return_check.dispatches(data))) for a,b,data in edits]
        self.assertEqual(durations,[13,1,10,5,25,6,7,1])
        self.assertEqual(durations,[len(camp.windows.decode(self.parent[1],a,b)) for a,b,_ in edits])
        self.assertEqual(camp.ANSWER[1],"Our trek to")
        self.assertEqual(camp.word_gaps(camp.place_ink()),[5,5,5])
        for pos in (0x2F75CF,0x2F7605,0x2F7680,0x2F769D,0x2F76C8):
            self.assertEqual(image[pos],0x2C)
        self.assertEqual(image[0x2F7681],0x24)

    def test_small_and_expanded_guards(self):
        image = self.trial[1]
        code,split = camp.assemble(0xEF88AC,0x2F892C)
        large,expanded = camp.assemble(0xEF88AC,0x2F892C,expanded=True)
        self.assertEqual((len(code),len(large)),(189,200))
        self.assertEqual(split[1:],expanded[1:])
        self.assertNotEqual(split[0],expanded[0])
        self.assertEqual(image[camp.guard.CODE:camp.guard.CODE+len(code)],code)
        self.assertEqual(r.sha(image[camp.guard.CODE:camp.guard.MASKS]),
                         "102f9ea409195232215ce2c1729d39ef97c2b7031ebc7192ae03a74bb84de16b")
        self.assertEqual(image[camp.CODE:camp.LIMIT],camp.handler(self.parent[1]))
        for reader in (code,large):
            jsr = reader.index(bytes.fromhex("22408cef"))
            self.assertEqual(reader[jsr-8:jsr-2],bytes.fromhex("AD25D5C92477"))
            self.assertEqual(reader[jsr+6+reader[jsr+5]:][:5],bytes.fromhex("A57BC970D5"))
        self.assertEqual(image[0x23CD79:0x23CD7D],bytes.fromhex("5C308DEF"))

    def test_reject_changed_data(self):
        for pos in (camp.START+5,camp.CODE,camp.LIMIT-1,camp.DEST,0x3D1498,
                    camp.guard.CODE+56,0x23CD79,0x2DCAC0,0x2DC440):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_mesen_cases(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for key,name in camp.CASES.items():
                for label,cart,calls in (("base",self.parent,camp.LOOKUPS),("trial",self.trial,camp.NAMES)):
                    camp.replay(Path(tmp),key+"-"+label,cart,label=="trial")
                    env = runner.call_args.kwargs["env"]
                    self.assertEqual(env["RS_HAZEL_CALLS"]," ".join(f"{pc:06X}" for pc in calls))
                    self.assertEqual(env["RS_HAZEL_PLACE"],f"{calls[1]:06X}")
                    self.assertEqual(env["RS_HAZEL_NAME"],name.ljust(8,b"P").hex() if key!="default" else "")
                    self.assertEqual(env["RS_RETURN"],"852")
                    self.assertEqual(env["RS_GUARD_PC"],"EF74CF")
                    self.assertEqual(Path(env["RS_BANK"]).name,"camp_hazel.lua")
                with self.assertRaises(ValueError):
                    camp.verify_names([],key,True)
            expanded = self.trial[0],self.trial[1]*2,*self.trial[2:]
            camp.replay(Path(tmp),"default-expanded",expanded,True)
            env = runner.call_args.kwargs["env"]
            self.assertEqual(env["RS_HAZEL_CALLS"],"4375CA 437619 4376C3")
            self.assertEqual(env["RS_GUARD_PC"],"4374CF")

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in camp.CASES:
                for suffix in ("-base","-trial"):
                    folder = root/(key+suffix)
                    folder.mkdir()
                    for n in range(30,36):
                        (folder/f"page{n}.png").write_bytes(key.encode())
            camp.gallery(root)
            html = (root/"camp-hazel-review.html").read_text()
            for label in ("Alder","Hazel"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),14)
            self.assertEqual(html.count("data:image/png;base64,"),28)


if __name__=="__main__":
    unittest.main()
