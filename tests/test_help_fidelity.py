"""Exact wording, measured ink bounds and assisted renderer checks."""
import unittest

from tools import help_fidelity as helptext


class ExactHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=helptext.r.WORK/"rowan4"
        path=cls.root/"test.sfc"
        if path.exists():
            cls.image=path.read_bytes()
        else:
            from tools import rowan_build
            cls.image=rowan_build.build()[1]
        cls.rows=helptext.measure(cls.image)
        cls.by_id={x["k"]:x for x in cls.rows}

    def test_fit_and_exact_whitespace(self):
        self.assertEqual(len(self.by_id),145)
        self.assertEqual(helptext.Counter(len(x["budgets"]) for x in self.rows),{1:38,2:107})
        self.assertEqual(helptext.Counter(len(x["lines"]) for x in self.rows),{2:61,3:78,4:6})
        self.assertEqual([x["k"] for x in self.rows if x["current"]],[113,204])
        for x in self.rows:
            self.assertEqual(" ".join(x["lines"]),x["steam"])
            self.assertIn("]",x["lines"][0])
            self.assertLessEqual(max(x["widths"]),208)
            for text in x["lines"]:
                self.assertEqual(len(helptext.mask(text,13)),416)
            if x["current"]:
                self.assertEqual(" ".join(x["current"]),x["steam"])
        self.assertIn("]  Hit"," ".join(self.by_id[111]["lines"]))
        self.assertTrue(" ".join(self.by_id[134]["lines"]).endswith(" "))
        self.assertIn("a critical damage."," ".join(self.by_id[113]["current"]))

    def test_font_and_exact_boundaries(self):
        self.assertEqual(set(helptext.FONT)-set(helptext.batch.FONT),{"[","]"})
        for key,w,h in ((113,[204,171],[13,11]),(204,[181,124],[12,9])):
            x=self.by_id[key]
            self.assertEqual(x["budgets"],h)
            self.assertEqual([helptext.width(t) for t in x["current"]],w)
            with self.assertRaises(ValueError):
                helptext.mask(x["current"][0],h[0]-1)
        self.assertIn(208,self.by_id[197]["widths"])
        with self.assertRaises(ValueError):
            helptext.wrap("Drop the targeting words.",helptext.FULL)

    def test_conflicting_descriptors_are_preserved(self):
        self.assertEqual([x["k"] for x in self.rows if x["conflicts"]],[57,75,135,164,193])
        self.assertEqual([x["k"] for x in self.rows if x["effects"]],[57,135,156,192,210])
        self.assertEqual(len(self.by_id[135]["conflicts"]),2)
        self.assertIn("[Attack/Long/Single Foe]",self.by_id[135]["lines"][0])
        self.assertIn("敵全体",self.by_id[135]["japanese"])
        self.assertIn("眠りとマヒ",self.by_id[192]["japanese"])

    def test_assisted_menu_evidence(self):
        folder=helptext.OUT/"trial"
        if not folder.is_dir():
            self.skipTest("Capture the local Mesen evidence with tools.help_fidelity --capture")
        report=helptext.verify(self.root,folder,self.image)
        self.assertEqual([report[k]["shots"] for k in ("skills","spells")],[45,48])
        self.assertEqual([report[k]["draws"] for k in ("skills","spells")],[102,119])
