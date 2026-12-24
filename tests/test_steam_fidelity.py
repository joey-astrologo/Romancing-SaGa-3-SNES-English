import unittest
from tools import steam_fidelity as sf, rowan_build, camp_juniper


class SteamFidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trial=rowan_build.build()

    def test_installed_story(self):
        rows=sf.audit(self.trial)
        self.assertEqual(len(rows),130)
        self.assertEqual([x["line"] for x in rows if x["group"]=="Review"],
                         [60876,60902,60972,60989,61003,61177,61239,61252,61274,
                          61311,61327,61343,61350,61373,61383,61412,61458])
        self.assertTrue(all(x["event"] in ("852","853","854","855","856","857")
                            for x in rows if x["group"]=="Review"))

    def test_whitespace_only(self):
        sf.require_source("Fine. \nSuit yourself. ⏸","Fine. Suit yourself.")
        for wrong in ("Fine. Suit yourself!","Fine, suit yourself.","Suit yourself."):
            with self.assertRaisesRegex(ValueError,"differs"):
                sf.require_source("Fine. Suit yourself.",wrong)
        self.assertEqual(sf.expand("Thanks, [*NPCname $03]."),"Thanks, Thomas.")
        with self.assertRaisesRegex(ValueError,"Unresolved"):
            sf.expand("[*NPCname $09]")

    def test_literal_war_council(self):
        from contextlib import closing
        import sqlite3
        with closing(sqlite3.connect((sf.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            source=dict(db.execute("SELECT line,en FROM messages WHERE label='openg20'"))
        layout=camp_juniper.layout()
        self.assertEqual(set(layout),set(source))
        self.assertEqual(len(layout),13)
        for line,pages in layout.items():
            sf.require_source(sf.expand(source[line])," ".join(t for page in pages for t in page))
