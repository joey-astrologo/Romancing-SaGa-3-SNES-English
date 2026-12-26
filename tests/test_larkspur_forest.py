"""Keep both 49F callers and the previous timed English sequence intact."""
import re
import unittest
from tools import larkspur_forest_check as c

s=c.s


class ForestConversation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()
        cls.info=s.event(cls.base)
        cls.trial=s.build(cls.base)

    def test_ownership(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        self.assertEqual(self.info['events'],{0x49f:(0x757488,0x757738),0x4a1:(0x757739,0x7577a9)})
        self.assertEqual([(a,len(v))for a,v in self.info['edits']],
                         [(0x41171b,5),(0x411725,5),(0x757488,802),(0x74bae1,101)])
        for a,z in [(s.OLD,s.LIMIT),(s.MASK,s.MASK+len(s.OLD_BITS)),(0x3b0000,0x3c0000)]:
            self.assertEqual(self.base[a:z],self.trial[a:z])
        d=self.info['delta']
        self.assertEqual(self.trial[s.TAIL+d:s.LIMIT+d],self.base[s.TAIL:s.LIMIT])
        self.assertEqual(sum((s.TAIL+d)<=pc<s.LIMIT+d for pc in self.info['marks']),21)
        self.assertEqual(self.trial[0x75779a:0x75779d],s.END)

    def test_select_role(self):
        for a,m,z in self.info['branches'].values():
            self.assertEqual(self.trial[a-5:a],s.h('3330cc4e')+bytes([m-a]))
            self.assertEqual(self.trial[m-2:m],bytes([0x4e,z-m]))
            self.assertEqual(self.trial[m:m+2],s.h('50ff'))
        self.assertEqual(tuple(self.info['lines']),(47038,47048,47057,47182,47194))

    def test_source(self):
        for addr in (0x41171b,s.MASK,s.TAIL,0x3b1298,0x756c73,0x3b3622,0x3b3797):
            data=bytearray(self.base)
            data[addr]^=1
            with self.subTest(addr=addr),self.assertRaises(ValueError):
                s.source(data)
        with self.assertRaises(ValueError):
            s.event(self.trial)

    def test_visits(self):
        self.assertEqual(c.verify(),dict(selectors=3072,probes=74184,hits=3850,pairs=8,
                                        frames=32575,panels=42,marks=104))

    def test_gallery(self):
        html=c.gallery()
        self.assertEqual(html,(c.ROOT/'index.html').read_text())
        paths=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(paths),34)
        self.assertTrue(all((c.ROOT/x).is_file()for x in paths))
