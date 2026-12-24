"""Pin pilot speech, default lookups and menu choices to their installed bytes."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from tools import pilot_fidelity as pilot


class PilotFidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build=pilot.latest.pilot()
        rom,(image,_,_,report)=cls.build
        spans=[(int(key,16),int(d["start"],16)-0xc00000,int(d["end"],16)-0xc00000)
               for key,d in report["events"].items()]
        cls.trial=(rom,image,report,{},spans,set())
        cls.result=pilot.audit(cls.trial)
        cls.by_id={record["line"]:record for record in cls.result["records"]}

    def test_inventory(self):
        result=self.result
        self.assertEqual((result["events"],result["text_ids"],result["exact"],result["changed"]),(4,22,18,4))
        self.assertEqual(result["changed_ids"],[59803,59818,59872,59891])
        self.assertEqual(result["unresolved_ids"],[])
        self.assertEqual(result["control_ids"],[59701])
        self.assertEqual(len(self.by_id),len(result["records"]))
        self.assertEqual([k for k,row in self.by_id.items() if row["kind"]=="choice"],[62406,62408])
        self.assertEqual(self.by_id[59594]["event"],"849")
        self.assertEqual(self.by_id[59701]["variants"][0]["source"],"")
        for line in result["changed_ids"]:
            self.assertEqual(self.by_id[line]["event"],"84A")
            self.assertFalse(self.by_id[line]["variants"][0]["same"])

    def test_routes_and_substitutions(self):
        thomas,other=self.by_id[59720]["variants"]
        self.assertEqual(thomas["delivered"],"Thomas, ya mind if I talk to Ellen?")
        self.assertEqual(other["delivered"],"Tom, ya mind if I talk to Ellen?")
        self.assertNotEqual(thomas["address"],other["address"])
        self.assertEqual(len(self.by_id[59720]["offsets"]),3)
        self.assertTrue(thomas["same"] and other["same"])
        self.assertIn("Sarah cute",self.by_id[59231]["variants"][0]["delivered"])
        self.assertEqual(self.by_id[59793]["variants"][0]["delivered"],"Sarah,")
        self.assertIn("Yarmouth docked in Myules.",self.by_id[59844]["variants"][0]["delivered"])
        self.assertIn("to Loanne.",self.by_id[59872]["variants"][0]["delivered"])
        reply=self.by_id[59891]["variants"][0]
        self.assertEqual(reply["delivered"].replace(" Julian,",""),reply["source"])
        self.assertNotEqual(pilot.normalize("We can."),pilot.normalize("We can!"))
        self.assertEqual(pilot.normalize("  We\n can."),"We can.")
        with self.assertRaises(ValueError):
            pilot.variants(["*place $FF"],59844)
        with self.assertRaises(ValueError):
            pilot.variants(["*julian","Tom,","*endjulian","*pause"],59720)

    def test_must_be_installed(self):
        _,image,report,_,spans,_=self.trial
        data=bytearray(image)
        for p in (pilot.selector.TABLE,pilot.cartridge.FINAL_WIDTHS+43,pilot.cartridge.TRIAL_MASKS+44*64-1,
                  pilot.cartridge.LETTERS+127,pilot.tavern_end.TABLE,pilot.tavern_end.MASKS+26*64-1,
                  *(a for _,a,b in spans),*(b-1 for _,a,b in spans)):
            data[p]^=1
            with self.subTest(offset=p),self.assertRaises(ValueError):
                pilot.proof(data,dict(report,sha256=pilot.r.sha(data)),spans,self.build)
            data[p]^=1
        with self.assertRaises(ValueError):
            pilot.proof(image,report,spans[:-1],self.build)

    def test_raw_cells_and_html(self):
        with closing(sqlite3.connect((pilot.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            for line,row in self.by_id.items():
                raw,=db.execute("SELECT en_cells FROM messages WHERE line=?",(line,)).fetchone()
                self.assertEqual(row["cells"],json.loads(raw))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            result=pilot.write(self.trial,root)
            self.assertEqual(json.loads((root/"results.json").read_text()),result)
            html=(root/"index.html").read_text()
            self.assertEqual(html.count('<article id="line-'),23)
            self.assertEqual(html.count('data-status="Changed"><header>'),4)
            self.assertIn("<mark> Julian,</mark>",html)
        a,b=pilot.highlight("a <x>","a <y>")
        self.assertNotIn("<x>",a)
        self.assertIn("&lt;y&gt;",b)
