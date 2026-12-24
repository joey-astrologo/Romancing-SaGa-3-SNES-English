"""Offline checks for exact Steam wording in the camp council."""
import unittest
from unittest.mock import patch

from tools import camp_council as c, camp_julian, camp_literal, juniper_checks, rowan_build


class CouncilSteam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        first=juniper_checks.english(rowan_build.build(),mp=True)[0]
        cls.parent=camp_julian.build(camp_literal.build(first))
        cls.info=c.compile_event(cls.parent)

    def test_layout(self):
        pages=c.source_pages()
        self.assertEqual(pages,{k:tuple(" ".join(p) for p in v) for k,v in c.layout().items()})
        self.assertEqual(list(map(len,pages.values())),[3,3,3,1,3])
        self.assertNotIn("Loanne"," ".join(pages[60902]))
        self.assertIn("Count Leonid has been a friend to Loanne",pages[60972][0])
        self.assertIn("Monika does not return",pages[61003][1])
        with patch.object(c,"SOURCE","changed"),self.assertRaises(ValueError):
            c.source_pages()

    def test_compiler(self):
        info=self.info
        self.assertEqual((info["end"],len(info["data"]),info["moved"][0x446A83]),(0x420D9A,3482,0x420D8B))
        self.assertEqual(c.r.sha(info["data"]),"6461d531b804f0d4e4467f97999a629ab940d8e8abaeab2ceebd46be4a84b137")
        self.assertEqual((len(info["bits"]),len(info["default"]),len(info["edited"])),(636,37,37))
        self.assertFalse(info["default"]&info["edited"])
        self.assertEqual(len(info["calls"]),21)
        for p in info["bits"]:
            self.assertTrue(0x50<=info["data"][p-c.START-1]<=0x5F)
        for taps in info["waits"].values():
            self.assertTrue(all(info["data"][p-c.START]==0x2C for p in taps))
        for old,new in info["moved"].items():
            if old!=c.END:
                self.assertEqual(self.parent[old],info["data"][new-c.START])
        self.assertEqual(c.r.sha(info["masks"]),"43fea17df9cf0605aa16bffd74de5b85d6214c50b1a44fa46ab1954e33eab77c")
        self.assertEqual(c.r.sha(c.assemble(info)),"5f750493490d30edceec2aa037b93298c2b56653a224db8c4c9ca8ea6273d6fd")

    def test_edited_branches(self):
        for key,pc in zip(("Warning","Doubt","Sunlight"),c.LOOKUPS):
            resume=self.info["calls"][key]
            self.assertEqual(resume,int(pc,16)+2)
            data=self.info["data"][resume-c.START-2:]
            self.assertEqual(data[:3],bytes.fromhex("4a064e"))
            offset=data[3]+4
            self.assertEqual(data[offset-2],0x4E)
            self.assertEqual(data[offset],0x24 if key=="Sunlight" else 0xE8)
            self.assertIn(data[offset+data[offset-1]],(0x24,0x2C))
        self.assertEqual(len(set(c.LEGACY)),17)

    def test_install(self):
        image=c.build(self.parent)
        self.assertEqual(c.r.sha(image),c.RESULT)
        self.assertEqual(image[c.START:self.info["end"]],self.info["data"])
        self.assertEqual(image[c.STOP:c.CODE-0x3000],self.parent[c.STOP:c.CODE-0x3000])
        self.assertEqual(image[0x451060:0x451066],self.parent[0x451060:0x451066])
        self.assertEqual(image[0x45024E:0x450254],bytes.fromhex("5c003045eaea"))
        self.assertEqual({c.START+p+1 for p in range(c.STOP-c.START)
                          if image[c.juniper_bank.BITMAP+p//8]&(1<<(p%8))},self.info["bits"])
        with self.assertRaises(ValueError):
            c.build(image)
