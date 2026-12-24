"""Name field behavior across empty submission, re-selection and custom input."""
import unittest

from tools import creation_empty as empty


class EmptyName(unittest.TestCase):
    def test_empty_paths(self):
        for name in empty.labels.ROUTES[:8]:
            self.assertEqual(empty.expected(860,name),("",False,"A"))
            self.assertEqual(empty.expected(950,name),("",False,""))
            for t in (560,1190,1310,1370,1760):
                self.assertEqual(empty.expected(t,name),(name,True,""))
            self.assertEqual(empty.expected(1430,name),(name[:-1],False,"A"))
            self.assertEqual(empty.expected(1490,name),(name[:-1],False,""))
            for removed in range(1,9):
                self.assertEqual(empty.expected(1820+removed*30,name),(name[:-removed],False,"A"))

    def test_lowercase_page(self):
        for t,text,preview in ((2180,"","a"),(2210,"A","a"),(2240,"Aa","a"),
                               (2300,"Aa",""),(2360,"Aa",""),(2420,"Aa","")):
            self.assertEqual(empty.expected(t,"Katarina"),(text,False,preview))
        self.assertEqual(empty.name_entry.encode("Aa"),bytes.fromhex("E651"))
