"""Literal Steam 854 question, lookup branches and response."""
import unittest
from unittest.mock import patch

from tools import camp_julian as c, camp_literal, juniper_checks, regression as r, rowan_build


class JulianSteam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info=c.compile_event(r.rom_bytes())

    def test_text(self):
        source=c.source_pages()
        self.assertEqual({k:tuple(" ".join(p) for p in v) for k,v in c.layout().items()},source)
        self.assertEqual(source[61311],("Can the few of us really shield Lady Monika from harm?",))
        self.assertEqual(len(source[61327]),3)
        self.assertNotIn("Julian"," ".join(source[61327]))
        self.assertEqual(source[61350],("C'mon! We've not a moment to lose!",))
        with patch.object(c,"SOURCE","changed"),self.assertRaises(ValueError):
            c.source_pages()

    def test_live_name(self):
        info=self.info
        self.assertEqual((info["lookup"],info["end"],info["extra"]),(0x424C53,0x424E10,0x424C69))
        self.assertEqual((len(info["data"]),len(info["bits"]),len(info["pauses"])),(528,95,6))
        self.assertEqual(r.sha(info["data"]),"0809e13f5e2f022d9519c880f2412a0a499c38bc9a644b6e0c88f7ff00393816")
        self.assertEqual(info["data"][0x53:0x56],bytes.fromhex("4a064e"))
        self.assertEqual(info["data"][0x69:0x6b],bytes.fromhex("2c24"))
        self.assertTrue(info["edited"].isdisjoint(info["normal"]))
        self.assertEqual(len(info["edited"]),4)
        self.assertEqual(len(info["normal"]),4)
        for p in info["bits"]:
            self.assertTrue(0x50<=info["data"][p-c.START-1]<=0x5F)
        self.assertEqual(r.sha(info["masks"]),"c4581d18dbab98fb6e3fb740ddb9f63f4526e63be6179b0a0d945dba545e1394")
        self.assertEqual(r.sha(c.assemble(info)),"a910bdb7ec49b972c286274ec42fe34450ce64ee299916ba197777fc0cbb61cd")

    def test_spacings(self):
        for key,offset in (("renamed",15),("custom",20)):
            pages=list(c.views(key))
            self.assertEqual(len(pages),8)
            self.assertEqual(pages[1][1][-1][:3],("from harm?",offset,4))
        from tools import latin
        row=list(c.views("default"))[0][1][-1][0]
        ink={(x,y+32) for x,y in latin.compose(row,c.batch.FONT)[0]}
        self.assertEqual(c.gaps(ink),[5,5])

    def test_parent_and_build(self):
        image=camp_literal.build(juniper_checks.english(rowan_build.build(),mp=True)[0])
        result=c.build(image)
        self.assertEqual(r.sha(image),c.PARENT)
        self.assertEqual(r.sha(result),"59fd49e1a5f7987d7db692d19048808793158ea3a767d58966552090f8b5b237")
        self.assertEqual(image[0x424000:c.START],result[0x424000:c.START])
        self.assertEqual(result[c.START:self.info["end"]],self.info["data"])
        self.assertEqual(result[0x45000D:0x450011],image[0x45000D:0x450011])
        self.assertEqual(result[0x451060:0x451066],bytes.fromhex("5c001145eaea"))
        with self.assertRaises(ValueError):
            c.build(result)
