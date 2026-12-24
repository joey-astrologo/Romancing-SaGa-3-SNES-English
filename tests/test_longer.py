"""Timing extensions must preserve the Steam text and the original scene controls."""
from contextlib import closing
import json
import sqlite3
import unittest

from tools import longer_check as longer, regression as r, return_check, sfc, window_batch as compiler, windows


class Longer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            cls.before = compiler.scan(db,cls.rom,exact_timing=True)["events"]
            cls.report = compiler.scan(db,cls.rom)
            cls.events = cls.report["events"]
            cls.cells = {p["line"]:json.loads(db.execute("SELECT en_cells FROM messages WHERE line=?",
                         (p["line"],)).fetchone()[0]) for _,p in cls.items()}

    @classmethod
    def items(cls):
        return [(n,p) for n,e in cls.events.items() for p in e["passages"] if "extra" in p]

    def test_all_29_and_only_those(self):
        stats = self.report["stats"]
        self.assertEqual((stats["outside_pilot"],stats["copies"],stats["after_call"]),(98,48,28))
        self.assertEqual((stats["longer"],stats["retimed"]),(29,3))
        self.assertEqual(len(set(n for n,_ in self.items())),21)
        self.assertNotIn("extra dispatches",stats["outcomes"])
        for n,e in self.events.items():
            old = self.before[n]
            self.assertEqual(len(old["passages"]),len(e["passages"]))
            if not any("extra" in p for p in e["passages"]):
                self.assertEqual(e,old)
            for prev,p in zip(old["passages"],e["passages"]):
                if prev.get("issue")=="extra dispatches":
                    self.assertEqual((prev["line"],prev["extra"]),(p["line"],p["extra"]))
                    self.assertIn("payload",p)
                    self.assertIn("copy",e)
                else:
                    self.assertEqual({k:v for k,v in prev.items() if k!="relative"},
                                     {k:v for k,v in p.items() if k!="relative"})

    def test_steam_words_and_dispatch_counts(self):
        for n,p in self.items():
            with self.subTest(line=p["line"]):
                cells = self.cells[p["line"]]
                self.assertEqual(" ".join(row["text"] for row in p["rows"]).split(),
                                 " ".join(c for c in cells if not c.startswith("*")).split())
                a,b = (int(p[k],16) for k in ("offset","stop"))
                stock = len(windows.decode(self.rom,a,b))
                data = bytes.fromhex(p["payload"])
                self.assertEqual(len(list(return_check.dispatches(data))),stock+p["extra"]+p["padding"])
                at = p["relative"]+len(data)
                blob = bytes.fromhex(self.events[n]["copy"])
                self.assertEqual(blob[p["relative"]:at],data)
                if "wait" in p:
                    self.assertEqual(blob[at:at+3],bytes((0x2B,p["wait"],0x2A)))
                    self.assertEqual(2*(32-p["wait"]),p["extra"]+p["padding"])
                else:
                    self.assertEqual(blob[at:at+2],b"\x2c\x2a")
                    self.assertEqual(p["padding"],0)

    def test_timing_is_separate_from_width(self):
        win = windows.Window(9,3)
        result = compiler.compile_line(list("Withdraw."),win,3,extend=True)
        self.assertEqual((result["extra"],result["padding"],result["rows"][0]["pixels"]),(1,0,52))
        for tokens,issue in ((list("W"*30),"long word"),(["W","*pause","W"],"multiple pages"),
                             (list("Ellen"),"would scroll")):
            result = compiler.compile_line(tokens,windows.Window(2,1),1,extend=True)
            self.assertEqual(result["issue"],issue)

    def test_no_arbitrary_timer_edits(self):
        data = bytes.fromhex("50 2B 20 2A")
        ops = windows.decode(data,0,len(data))
        record = dict(offset="000000",size=1,issues=[])
        states = {0:{(0,windows.Window(9,3))},1:set()}
        result = compiler.passage(data,ops,states,record,data[:1],list("Ellen"))
        self.assertEqual(result["issue"],"unreviewed timing")
        for key,p in self.items():
            if "wait" not in p:
                continue
            a,b = next((a,b) for n,_,a,b in sfc.event_ranges(self.rom) if n==int(key,16))
            with self.assertRaisesRegex(ValueError,"Missing timed wait"):
                compiler.assemble(self.rom,windows.decode(self.rom,a,b),[{k:v for k,v in p.items() if k!="wait"}])
            with self.assertRaisesRegex(ValueError,"Unsafe timed wait"):
                compiler.assemble(self.rom,windows.decode(self.rom,a,b),[dict(p,wait=p["wait"]-1)])

    def test_trial_images(self):
        pins = json.loads((r.TEST/"longer.json").read_text())
        scenes = {(n,int(line)) for n,records in pins["scenes"].items() for line in records}
        self.assertEqual(scenes,{(n,p["line"]) for n,p in self.items()})
        self.assertFalse(longer.OFFSCREEN.intersection(longer.ORIGINS))
        self.assertEqual({line for n,line in scenes},longer.OFFSCREEN.union(longer.ORIGINS))
        for lang in ("jp","en"):
            image,pages = longer.sample(self.rom,self.events,lang=="en")
            self.assertEqual(r.sha(image),pins["samples"][lang]["image"])
            self.assertEqual(len(pages),29)
        self.assertEqual({n:r.sha(trial) for n,trial in longer.trials(self.rom,self.events)},pins["images"])
