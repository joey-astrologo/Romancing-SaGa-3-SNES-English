"""The expanded keyboard and camp trial must compose without changing each other."""
import unittest

from tools import elm_build as elm, regression as r, rowan_build


class ElmIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=elm.tavern.expanded(rowan_build.build())
        cls.trial=elm.combine(cls.source)

    def test_merged_headers_and_regions(self):
        before=elm.camp.build(self.source,center=True)
        self.assertEqual(r.sha(self.trial),elm.SHA)
        p=0
        for start,size in ((0xffdc,4),(0x587fe,5),(0x6a26a,5),(0x26ed08,77),(0x40ffdc,4),
                           (0x450100,192),(0x4510b4,4),(0x455000,190)):
            self.assertEqual(self.trial[p:start],before[p:start])
            self.assertNotEqual(self.trial[start:start+size],before[start:start+size])
            p=start+size
        self.assertEqual(self.trial[p:],before[p:])
        total=sum(self.trial)&65535
        for pos in (0xffdc,0x40ffdc):
            self.assertEqual(self.trial[pos:pos+4],(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little"))

    def test_preexisting_code_cannot_be_overwritten(self):
        with self.assertRaises(ValueError):
            elm.combine(self.trial)
        with self.assertRaises(ValueError):
            elm.names.install(self.trial,align=True)
