"""Check Julian's 854 branch and live Monika lookup."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_spruce as camp, latest, linden_build, regression as r


class CampSpruce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = linden_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_layout(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"621cfbcb37de208c2ee46789acca2731484433df77e1e2c8b568a64880261f0e")
        self.assertEqual(report["spruce_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(53,118,1626))
        self.assertEqual(report["used"],[8037,8179,8083])
        self.assertEqual(report["overflow_used"],[1525,65,183])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":373})
        self.assertEqual([n for _,n in report["script_gaps"]],[155,13,109,11,959,1353])
        self.assertEqual(report["scripts"],self.parent[2]["scripts"]+183)
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(rows,self.parent[4]+[(0x854,0x2F8800,0x2F88B7)])
        for _,a,b in self.parent[4]:
            self.assertEqual(image[a:b],self.parent[1][a:b])
        self.assertEqual(image[0x2F8800:0x2F88B7],bytes.fromhex(events["854"]["copy"]))
        self.assertEqual(image[camp.START:camp.END],rom[camp.START:camp.END])

    def test_selector_and_markers(self):
        rom,image,report,_,rows,bits = self.trial
        mb = camp.mb
        self.assertEqual(camp.selector.verify(rom,image,rows,table=mb.TABLE),
                         dict(address="EDFC00",size=371,entries=53,lookups=3072,unchanged=3019))
        self.assertEqual(image[mb.INDEX:mb.INDEX+384],mb.index_rows(rows))
        self.assertEqual(image[mb.TABLE+371:mb.CODE],self.parent[1][mb.TABLE+371:mb.CODE])
        self.assertEqual(image[mb.BITMAP:mb.TABLE],self.parent[1][mb.BITMAP:mb.TABLE])
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+512],camp.nxt.bitmaps(bits)[1])
        self.assertEqual(len(bits-self.parent[5]),11)
        self.assertTrue(all(0xEF8800<pc<0xEF8860 for pc in bits-self.parent[5]))

    def test_cursor_map_and_original_branch(self):
        rom,image,_,events,*_ = self.trial
        mapping = camp.cursor_map(self.trial)
        moved = mapping.pop("854")
        self.assertEqual(mapping,camp.linden.cursor_map(self.parent))
        self.assertEqual(set(moved),{camp.mb.BUS+x for x in [*camp.windows.decode(rom,camp.START,camp.END),camp.END]})
        for before,after in ((0xFC29F4,0xEF8800),(0xFC2A15,0xEF8839),(0xFC2A17,0xEF883B),
                             (0xFC2A23,0xEF8860),(0xFC2A24,0xEF8861),(0xFC2A7A,0xEF88B7)):
            self.assertEqual(moved[before],after)
        self.assertEqual(image[0x2F7571:0x2F7576],bytes.fromhex("33 30 CC 08 54"))
        self.assertEqual(image[0x2F8800:0x2F8818],rom[camp.START:camp.FIRST])
        self.assertEqual(image[0x2F8839:0x2F883B],bytes.fromhex("4a06"))
        self.assertEqual(image[0x2F8860:0x2F88B7],rom[camp.STOP:camp.END])
        a,b = events["854"]["question"]["parts"]
        self.assertEqual([len(list(camp.return_check.dispatches(bytes.fromhex(v["payload"])))) for v in (a,b)],
                         [8,11])
        self.assertTrue(bytes.fromhex(b["payload"]).startswith(camp.prev.SKIP*2+b"\x24"))

    def test_guard(self):
        code = camp.assemble(0xEF883B,0x2F88B7)
        self.assertEqual(len(code),189)
        self.assertEqual(len(camp.assemble(0xEF883B,0x2F88B7,expanded=True)),200)
        self.assertEqual([min(x for x,y in camp.page().ink(row)) for row in camp.page().lines],[1,1,1])
        self.assertEqual(self.trial[1][camp.guard.CODE:camp.guard.CODE+len(code)],code)
        self.assertEqual(self.trial[1][camp.guard.MASKS:camp.guard.MASKS+192],
                         self.parent[1][camp.guard.MASKS:camp.guard.MASKS+192])
        self.assertEqual(self.trial[3]["854"]["question"]["resume"],0xEF883B)
        with self.assertRaises(ValueError):
            camp.name_log([],"custom",True)

    def test_reject_changed_source(self):
        for pos in (camp.FIRST,camp.NAME,camp.DEST,camp.guard.CODE+110,camp.guard.MASKS,0x21A940,
                    camp.mb.TABLE+364,camp.mb.INDEX,camp.selector.CODE):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_name_fixture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for key,name in camp.guard.CASES.items():
                for label,cart,pc in (("base",self.parent,"FC2A15"),("trial",self.trial,"EF8839")):
                    camp.replay(Path(tmp),key+"-"+label,cart,label=="trial")
                    env = runner.call_args.kwargs["env"]
                    self.assertEqual(env["RS_GUARD_PC"],pc)
                    self.assertEqual(env["RS_GUARD_NAME"],name+"50"*(8-len(name)//2) if name else "")
                    self.assertEqual(env["RS_RETURN"],"852")
                    self.assertEqual(Path(env["RS_BANK"]).name,"camp_spruce.lua")

    def test_press_fixture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            camp.replay(Path(tmp),"custom-trial",self.trial,True,press=14269)
            self.assertEqual(runner.call_args.kwargs["env"]["RS_SPRUCE_PRESS"],"14269")
            camp.replay(Path(tmp),"custom-base",self.parent,False)
            self.assertNotIn("RS_SPRUCE_PRESS",runner.call_args.kwargs["env"])

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in ("julian","julian-late",*camp.guard.CASES):
                for suffix in ("-base","" if key.startswith("julian") else "-trial"):
                    folder = root/(key+suffix)
                    folder.mkdir()
                    if key.startswith("julian"):
                        (folder/"protect.png").write_bytes(key.encode())
                    else:
                        (folder/"page30.bin").write_bytes(bytes(1946))
            camp.gallery(root)
            html = (root/"camp-spruce-review.html").read_text()
            for label in ("Linden","Spruce"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),5)
            self.assertEqual(html.count("data:image/png;base64,"),10)
            with self.assertRaises(ValueError):
                camp.tile_png(bytes(1945))


if __name__=="__main__":
    unittest.main()
