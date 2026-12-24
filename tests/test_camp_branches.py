"""Offline source, control-flow and draft fit checks for the remaining 853 branches."""
from contextlib import closing
import sqlite3
import unittest

from tools import batch, camp_branches as branches, regression as r, sfc, windows


class CampBranches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=r.rom_bytes()
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.events=branches.survey(cls.rom,db)
        cls.lines={n:entry for e in cls.events.values() for n,entry in e["lines"].items()}
        cls.reader=windows.Program(cls.rom,{n:(a,b) for n,_,a,b in sfc.event_ranges(cls.rom)})
        cls.reader.analyze(0x852)

    def test_gates_and_shared_caller(self):
        self.assertEqual([(flag,target) for _,_,flag,target,*_ in branches.GATES],
                         [(0x35,0x858),(0x34,0x858),(0x36,0x857),(0x30,0x854),(0x31,0x855),(0x32,0x856)])
        self.assertEqual(self.reader.event(0x852)[0x3C285F].end,0x3C2861)
        for n in (0x855,0x856,0x857):
            self.assertEqual(self.reader.entries[n],{windows.State()})
            self.assertFalse(any(o.code in (windows.CALL,windows.DEST,0x32)
                                 for o in self.reader.event(n).values()))
        self.assertEqual(self.reader.event(0x853)[0x3C294B].code,0x48)

    def test_waits_and_breaks(self):
        self.assertEqual({n:(v["waits"],v["breaks"],v["en"].count("*pause")) for n,v in self.lines.items()},
                         {61373:(["FC2AA6"],["FC2A9D"],3),61383:(["FC2ABA"],[],1),
                          61412:(["FC2AFB","FC2B0C"],["FC2AF1","FC2AFC","FC2B05"],4),
                          61425:(["FC2B1C"],["FC2B18"],1),61436:([],[],0),61458:(["FC2B64"],["FC2B55"],1)})
        self.assertEqual([n for n,v in self.lines.items() if v["after"]!="2A"],[61436])
        self.assertEqual(self.reader.event(0x856)[0x3C2B2A].args,(0,6))

    def test_placement_and_scroll(self):
        for line,entry in self.lines.items():
            self.assertEqual(entry["window"],[7,1] if line==61436 else [9,3])
            self.assertEqual(entry["layer"],int(line>=61412))
        for pc in (0x3C2A8E,0x3C2AAA):
            ops=self.reader.event(0x855)
            self.assertEqual(ops[pc].args,(10,1,0x23))
            self.assertEqual(ops[pc+4].args,(12,4))
        for pc,scroll in ((0x3C2AFB,0),(0x3C2B0C,1)):
            (_,win),=self.reader.starts[pc]
            self.assertEqual(win.scrolls,scroll)

    def test_live_slots_and_widths(self):
        self.assertEqual({n:v["lookups"] for n,v in self.lines.items() if v["lookups"]},
                         {61383:["FC2AB7"],61425:["FC2B19"],61458:["FC2B61"]})
        self.assertEqual([batch.width(word) for word in ("Sarah","Sarah.","Sarah!","Brother.")],[31,34,34,45])
        self.assertEqual(self.lines[61458]["en"][:4],
                         ["I will pray fortune smiles on you in battle, ","*NPCname $FC",".","*pause"])
        self.assertEqual(self.lines[61436]["en"],["Okay, Sis!"])

    def test_estimates_and_rejections(self):
        self.assertEqual({n:(e["source_bytes"],e["draft_bytes"],e["blocks"]) for n,e in self.events.items()},
                         {"855":(79,142,18),"856":(102,241,38),"857":(63,110,13)})
        self.assertEqual([item["dispatches"] for v in self.lines.values() for item in v["budget"]],
                         [15,5,1,17,16,6,1,5,15,1])
        with self.assertRaisesRegex(ValueError,"live control"):
            branches.estimate(self.reader.event(0x855),0x3C2AB2,0x3C2ABA,("Come on,","Sarah."),9)
        with self.assertRaisesRegex(ValueError,"dispatch budget"):
            branches.estimate(self.reader.event(0x855),0x3C2AB2,0x3C2AB7,("<Sigh> Come on,",""),9)
        with self.assertRaisesRegex(ValueError,"Expected Hazel"):
            branches.hazel(self.rom,self.events)
