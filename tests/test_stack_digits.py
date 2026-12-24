import unittest
from tools import stack_digits as s, help_packet as helptext


class Stacks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.field.build(s.field.page.build((s.field.join.ROOT/"test.sfc").read_bytes()))
        cls.image=s.apply(cls.base)

    def test_all_counts(self):
        for n in range(100):
            tile=s.tiles(self.base,n)
            self.assertEqual(len(tile),128)
            self.assertFalse(any(tile[1::2]))
            observed={(x,y) for x in range(32) for y in range(16)
                      if tile[(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)]&(128>>(x%8))}
            expected={(x+19-i*10,y) for i,c in enumerate(reversed(str(n)))
                      for x,y in s.digits.digits_alder.glyph(self.base,int(c))}
            self.assertEqual(observed,expected)
        for n in (-1,100):
            with self.assertRaises(ValueError):
                s.tiles(self.base,n)

    def test_scopes(self):
        self.assertEqual(s.r.sha(self.image),s.SHA)
        self.assertEqual(s.r.sha(helptext.apply(self.image)),helptext.SHA)
        with self.assertRaises(ValueError):
            helptext.apply(self.base)
        with self.assertRaises(ValueError):
            s.apply(self.image)

    def test_paired_runs(self):
        result=s.verify(s.ROOT,self.image)
        self.assertEqual(result["amounts"],571)
        self.assertEqual(result["stacks"],13)
        self.assertEqual(result["menu"],60)
        self.assertEqual(result["exit"],2001)
        self.assertEqual(result["use"],79)

    def test_panacea_packet(self):
        result=helptext.verify(helptext.ROOT,helptext.apply(self.image))
        self.assertEqual(result["after"],13)
        self.assertEqual(result["cursor"],1)
        self.assertEqual(result["field"],9)
