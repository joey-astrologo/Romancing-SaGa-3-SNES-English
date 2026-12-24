"""Julian's name, Monika's reply and the departure at the end of event 854."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_alder as camp, camp_alder_pulses as pulses, latest, regression as r, spruce_build


class CampAlder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = spruce_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_layout(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"0e489314a414fee9954c1028fb1bd9896f196056e5af63c1f480cfe6713a4794")
        self.assertEqual(report["alder_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(53,121,1654))
        self.assertEqual(report["overflow_used"],[1525,65,300])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":401})
        self.assertEqual([n for _,n in report["script_gaps"]],[155,13,109,11,959,1236])
        self.assertEqual(report["scripts"],self.parent[2]["scripts"]+117)
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(rows,self.parent[4][:-1]+[(0x854,0x2F8800,0x2F892C)])
        for _,a,b in rows[:-1]:
            self.assertEqual(image[a:b],self.parent[1][a:b])
        self.assertEqual(image[0x2F8800:0x2F892C],bytes.fromhex(events["854"]["copy"]))
        self.assertEqual(image[camp.spruce.START:camp.spruce.END],rom[camp.spruce.START:camp.spruce.END])
        self.assertEqual(image[0x2F8800:0x2F886F],self.parent[1][0x2F8800:0x2F886F])

    def test_selector_and_markers(self):
        rom,image,report,_,rows,bits = self.trial
        mb = camp.mb
        self.assertEqual(camp.selector.verify(rom,image,rows,table=mb.TABLE),
                         dict(address="EDFC00",size=371,entries=53,lookups=3072,unchanged=3019))
        self.assertEqual(image[mb.INDEX:mb.INDEX+384],mb.index_rows(rows))
        self.assertEqual(image[mb.BITMAP:mb.TABLE],self.parent[1][mb.BITMAP:mb.TABLE])
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+512],camp.nxt.bitmaps(bits)[1])
        self.assertEqual(len(bits-self.parent[5]),28)
        self.assertEqual(sum(0xEF8800<=pc<0xEF892C for pc in bits),39)

    def test_cursor_map_and_original_branch(self):
        rom,image,_,events,*_ = self.trial
        mapping = camp.cursor_map(self.trial)
        moved = mapping.pop("854")
        control = camp.spruce.cursor_map(self.parent)
        self.assertEqual(set(moved),set(control.pop("854")))
        self.assertEqual(mapping,control)
        for before,after in ((0xFC2A32,0xEF886F),(0xFC2A3D,0xEF88AA),(0xFC2A3F,0xEF88AC),
                             (0xFC2A40,0xEF88AF),(0xFC2A55,0xEF88C4),(0xFC2A64,0xEF8905),
                             (0xFC2A6A,0xEF890B),(0xFC2A74,0xEF8926),(0xFC2A7A,0xEF892C)):
            self.assertEqual(moved[before],after)
        self.assertEqual(image[0x2F88AA:0x2F88AC],bytes.fromhex("4A00"))
        self.assertEqual(image[0x2F890B:0x2F890F],bytes.fromhex("50245050"))
        self.assertEqual(image[0x2F8926:0x2F892C],rom[0x3C2A74:0x3C2A7A])
        self.assertEqual(camp.offsets(self.parent,self.trial)[1],["EF889B","EF88A0","EF88A5","EF88A9"])
        self.assertEqual([camp.batch.width(line) for line in camp.TEXT],[126,62,91,99,47])
        self.assertEqual(events["854"]["alder"]["lines"],[61327,61343,61350])

    def test_guard_and_legacy_fallbacks(self):
        image = self.trial[1]
        code,split = camp.assemble(0xEF88AC,0x2F892C)
        large,wide = camp.assemble(0xEF88AC,0x2F892C,expanded=True)
        self.assertEqual((len(code),len(large)),(189,200))
        self.assertEqual(split[1:],wide[1:])
        self.assertNotEqual(split[0],wide[0])
        for (pc,data),(at,n) in zip(split,camp.PIECES):
            self.assertEqual((pc,len(data)),(at,n))
            self.assertEqual(image[pc:pc+n],data)
        self.assertEqual(image[camp.guard.CODE:camp.guard.CODE+len(code)],code)
        self.assertEqual(image[camp.guard.MASKS:camp.guard.MASKS+192],
                         self.parent[1][camp.guard.MASKS:camp.guard.MASKS+192])
        self.assertEqual(b"".join(image[pos:pos+64] for pos in camp.MASKS),
                         camp.guard.name_window.default_masks("Julian.",camp.batch.FONT,3))
        self.assertEqual(image[camp.VWF:camp.VWF+4],bytes.fromhex("5C3CCDE3"))

    def test_reject_changed_source(self):
        for pos in (camp.START+1,camp.END+5,camp.guard.CODE+110,camp.VWF,0x3D1480,
                    *camp.MASKS,*(pc for pc,_ in camp.PIECES)):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_name_fixture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for key,name in camp.CASES.items():
                for label,cart,pc in (("base",self.parent,"EF887A"),("trial",self.trial,"EF88AA")):
                    camp.replay(Path(tmp),key+"-"+label,cart,label=="trial")
                    env = runner.call_args.kwargs["env"]
                    self.assertEqual(env["RS_JULIAN_PC"],pc)
                    self.assertEqual(env["RS_JULIAN_NAME"],name.ljust(8,b"P").hex())
                    self.assertEqual(env["RS_GUARD_PC"],"EF8839")
                    self.assertEqual(env["RS_RETURN"],"852")
                    self.assertEqual(Path(env["RS_BANK"]).name,"camp_alder.lua")
                with self.assertRaises(ValueError):
                    camp.verify_actor([],key,True)

    def test_pulse_expectations(self):
        for label,(a,b) in camp.PULSES.items():
            shots = camp.extra(label)
            self.assertEqual([shots[t] for t in (a,b,b+36)],["name","once","hurry"])
            self.assertNotIn("reply",shots.values())
        for version,windows in pulses.WINDOWS.items():
            samples = [dict(window=i+1,offset=n,start=t,press=t+n,resume=(t+n if n>=3 else (27155 if i else 27110))+1)
                       for i,(_,t) in enumerate(windows) for n in pulses.OFFSETS]
            pulses.verify(version,samples)
            samples[4]["resume"] += 1
            with self.assertRaises(ValueError):
                pulses.verify(version,samples)

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in ("julian-pulse",*camp.CASES):
                for suffix in ("-base","" if key.startswith("julian") else "-trial"):
                    folder = root/(key+suffix)
                    folder.mkdir()
                    if key.startswith("julian"):
                        for name in ("name","once","hurry"):
                            (folder/(name+".png")).write_bytes(name.encode())
                    else:
                        (folder/"page31.bin").write_bytes(bytes(1946))
            camp.gallery(root)
            html = (root/"camp-alder-review.html").read_text()
            for label in ("Spruce","Alder"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),8)
            self.assertEqual(html.count("data:image/png;base64,"),16)


if __name__=="__main__":
    unittest.main()
