"""Guard the Loanne approach, the palace scene and its live names."""
import json
import unittest

from tools import yew_loanne as a


class YewLoanne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.SOURCE.read_bytes() if a.SOURCE.exists() else a.yew.images()[1]
        cls.trial=a.build(cls.base)
        cls.info=a.compile_event()

    def test_palace_source_and_parallel_scene(self):
        self.assertEqual(list(a.source()),list(a.ROWS))
        self.assertEqual([" ".join(v).strip() for v in a.ROWS.values()],[
            "Milord!", "Katarina! Are you all right!?", "Yes, Sire... Who's...?", "Ah, him?",
            "He's the one and only Tornado.", "I'm Khalid. Pleased to meet you.",
            "It's an honor. Glad to have you on our side.",
            "Baron Godwin is most likely in the throne room!", "Let's finish this!", ""])
        self.assertEqual(a.ROWS[62187][0]," "*7+"Let's finish this!")
        self.assertEqual(a.batch.width(a.ROWS[62187][0].strip())+2*(a.batch.width(" "*7)-1),144)
        rom=a.r.rom_bytes()
        space=a.sfc.search_space(rom)
        ranges=list(a.sfc.event_ranges(rom))
        for line,(lo,hi) in a.source().items():
            if line==62191:
                continue
            matches=[key for pos in a.sfc.occurrences(rom[lo:hi],space)
                     for key,_,start,end in ranges if start<=pos<end]
            self.assertEqual(matches,[0x860] if line==62138 else [0x414,0x860])

    def test_live_names_and_control_flow(self):
        names=self.info["names"]
        self.assertEqual(list(names),[7,4,0xfd,0x30])
        for slot,pc in names.items():
            self.assertEqual(self.trial[pc-2:pc],bytes((0x4a,slot)))
        self.assertEqual(names[0x30],names[0xfd]+2)
        self.assertEqual(a.batch.width("I'm WWWWWWWW."),96)
        self.assertEqual(self.info["waits"],[0x53406d,0x534099,0x5340bb,0x5340ef,
                                             0x534120,0x534171,0x5341b3,0x5341e8])
        self.assertEqual([self.trial[p] for p in self.info["waits"]],[0x2c]*8)
        for pc,at in self.info["moved"].items():
            self.assertEqual(self.trial[at],self.base[pc-0xc00000],hex(pc))
        for pc,count in ((0xfc3339,6),(0xfc33ea,1)):
            at=self.info["moved"][pc]
            self.assertEqual(self.trial[at-count:at],b"\x46"*count)

    def test_guarded_overlay(self):
        self.assertEqual(a.r.sha(self.trial),a.SHA)
        with self.assertRaisesRegex(ValueError,"Expected Yew"):
            a.build(self.trial)
        self.assertEqual(a.event_direct.SLOT.unpack_from(self.trial,a.SLOT),(0x4000,0x53,0x420f))
        self.assertEqual(len(self.info["script"]),527)
        self.assertEqual(len(self.info["bits"]),72)
        restored=bytearray(self.trial)
        for pc in self.info["bits"]:
            byte,bit=divmod(pc-0x530000,8)
            self.assertTrue(0x800<=byte<0x900)
            self.assertTrue(restored[0x540000+byte]&(1<<bit))
            restored[0x540000+byte]^=1<<bit
        for lo,hi in ((a.SLOT,a.SLOT+5),(0x533978,0x53397c),(0x542320,0x542322),
                      (0x542467,0x542469),(0x542370,0x542374),(0x5423f0,0x5423f4),
                      (0x534000,0x53420f),(0x534600,0x534773),(0x534800,0x534828),
                      (0x534840,0x534880),(0x534900,0x534cc0)):
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(a.army.prev.inventory_heading.checksum(restored),self.base)

    @unittest.skipUnless((a.ROOT/"evidence/results.json").exists(),"Requires Loanne recordings")
    def test_recorded_run(self):
        folder=a.ROOT/"evidence"
        report=a.verify(folder,self.base,self.trial)
        self.assertEqual(json.loads(json.dumps(report)),json.loads((folder/"results.json").read_text()))
        self.assertEqual(a.gallery(folder),(folder/"index.html").read_text())
        self.assertEqual((report["slots"],report["markers"],report["samples"]),(3072,1358,229379))
        field=report["field"]
        self.assertEqual((field["frames"],field["identical_wram"]),(14402,11510))
        self.assertEqual(field["returns"],(54139,57164,58543,59934,61433))
        self.assertEqual((field["entry"],field["idle"]),(63139,65484))
        self.assertEqual(field["live"],[63547,64609,65035,65039])
        self.assertEqual(field["pixels"],[205,691,1080,601,1312,1670,1876,2056,1512])
        for old,new in zip(field["control"],field["trial"]):
            self.assertEqual(old[1],new[1])
            self.assertLessEqual(abs(old[0]-new[0]),3)
        widths=[v["width"] for v in report["assisted"].values()]
        self.assertEqual((len(widths),min(widths),max(widths)),(17,5,72))
        with self.assertRaisesRegex(ValueError,"Wrong palace cartridge"):
            a.verify_pair(folder,candidate=a.PARENT)
