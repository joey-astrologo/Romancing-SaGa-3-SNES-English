"""Private Rowan text comparisons, archive IDs and exceptions."""
import unittest
from unittest.mock import patch

from tools import system_fidelity as audit


class SystemFidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = audit.r.WORK/"rowan4/test.sfc"
        if path.is_file():
            cls.image = path.read_bytes()
        else:
            from tools import rowan_build
            cls.image = rowan_build.build()[1]
        cls.report = audit.audit(cls.image)
        cls.rows = cls.report["rows"]
        cls.by_field = {(x["group"],x["field"]):x for x in cls.rows}

    def test_guard_and_counts(self):
        self.assertEqual(self.report["sha256"],audit.ROWAN)
        self.assertEqual(self.report["counts"],{"exact":672,"case":3,"edited":236,
                                                 "unmapped":47,"different slot":5,"fixed item":2})
        self.assertEqual(len(self.rows),len(self.by_field))
        self.assertEqual(len(self.rows),965)
        with self.assertRaisesRegex(ValueError,"frozen Rowan"):
            audit.audit(self.image[:-1])
        for x in self.rows:
            self.assertEqual(x["source"] is None,x["status"]=="unmapped")
            if x["status"]=="exact":
                self.assertEqual(x["installed"],x["steam"])

    def test_visible_text_comparison(self):
        self.assertEqual(audit.compare("Miss","Miss"),"exact")
        self.assertEqual(audit.compare("MISS","Miss"),"case")
        self.assertEqual(audit.compare("Hit\na foe.","Hit a foe."),"spacing")
        self.assertEqual(audit.compare("Gender:","Gender: "),"spacing")
        self.assertEqual(audit.compare("Yes","Yes."),"edited")
        self.assertEqual(audit.compare("Attack.","[Attack] Attack."),"edited")
        self.assertEqual(audit.compare("1 aurum","{A_GAINED} aurum"),"edited")
        self.assertEqual(audit.compare("Funds",None),"unmapped")

    def test_actual_skill_ink_and_titles(self):
        for name,total,status in (("Titles",28,"exact"),("Skill names",176,"exact"),
                                  ("Spell names",42,"exact"),("Skill help",103,"edited"),
                                  ("Spell help",42,"edited")):
            rows = [x for x in self.rows if x["group"]==name]
            self.assertEqual(len(rows),total)
            self.assertEqual({x["status"] for x in rows},{status})
        self.assertEqual(self.by_field["Skill names","skills 87"]["source"],"skills:106")
        knee = self.by_field["Skill help","16 · Knee Split"]
        self.assertEqual(knee["source"],"skill_help:17")
        self.assertIn("[Attack/Near/Single Foe]",knee["steam"])
        self.assertIn("\n",knee["installed"])
        with patch.dict(audit.tech_list.HELP,{16:"A|B"}),self.assertRaisesRegex(ValueError,"skill mask"):
            audit.audit(self.image)

    def test_payments_and_item_tokens(self):
        for key,identifier,result in (("ordinary 1",340,"edited"),("ordinary plural",340,"edited"),
                                      ("overflow 1",341,"edited"),("overflow plural",341,"exact")):
            row = self.by_field["Payments",key]
            self.assertEqual(row["status"],result)
            self.assertEqual(row["source"],f"system:{identifier}")
            self.assertEqual(row["source_tokens"],["{A_GAINED}"])
            self.assertEqual(row["installed_tokens"],row["source_tokens"])
            self.assertIn("aurums",row["steam"])
            self.assertEqual("aurums" in row["installed"],key.endswith("plural"))
        for item in ("Dragon Scale","Fish Scale"):
            row = self.by_field["Receipts",item]
            self.assertEqual(row["source"],"system:339")
            self.assertEqual(row["bindings"],{"{I_NAME}":item})
            self.assertEqual(row["source_tokens"],["{I_NAME}"])
            self.assertFalse(row["installed_tokens"])
            self.assertEqual(row["installed"],row["steam"].replace("{I_NAME}",item))
            self.assertEqual(row["status"],"fixed item")

    def test_registration_and_unmapped_rows(self):
        self.assertEqual(self.by_field["Equipment","3"]["installed"],"WP")
        self.assertEqual(self.by_field["Profile","3"]["installed"],"Tech")
        self.assertEqual(self.by_field["Use character","0"]["source"],"system:169")
        self.assertEqual(self.by_field["Growth","326"]["steam"],"SP Increased!")
        self.assertEqual(self.by_field["Growth","326"]["installed"],"WP Increased!")
        self.assertEqual(self.by_field["Inventory","items 147"]["unity"],"Four Leather")
        self.assertEqual(self.by_field["Inventory","items 147"]["status"],"unmapped")
        self.assertEqual({x["field"] for x in self.rows if x["status"]=="different slot"},
                         {"items 246","items 247","items 248","items 249","places 93"})
        self.assertEqual(self.by_field["Places","places 59"]["source_tokens"],[])
        self.assertEqual({x["installed"] for x in self.rows if x["status"]=="case"},{"MISS","STUN","BLIND"})
        pending = {x["source"]:x for x in self.report["pending"]}
        self.assertTrue({"system:316","system:319"} <= pending.keys())
        self.assertEqual(pending["system:342"]["source_tokens"],["{ACTION}"])
        self.assertTrue(pending.keys().isdisjoint(x["source"] for x in self.rows))
        self.assertNotIn("system:806",{x["source"] for x in self.rows})

    def test_html(self):
        html = audit.render(self.report)
        self.assertEqual(html.count("<tr data-group="),len(self.rows))
        self.assertIn("{A_GAINED}",html)
        self.assertIn("&lt;220A&gt;",html)
        self.assertNotIn("<220A>",html)
        self.assertNotIn("https://",html)
