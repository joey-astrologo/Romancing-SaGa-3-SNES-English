from unittest import TestCase
from tools import cinnamon_menus as t


class CinnamonMenus(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.source()
        cls.trial=t.apply(cls.base)

    def test_digits(self):
        review=t.audit(self.base)
        self.assertEqual(review,t.audit(self.trial))
        self.assertEqual(len(review['compact']),34)
        self.assertEqual(len(review['held']),7)
        self.assertEqual(review['fixture'],['F06-SPECIAL'])
        self.assertIn('E03-DELTA',review['held'])
        self.assertIn('F03-ROW',review['held'])

    def test_overlay(self):
        self.assertEqual(t.r.sha(self.trial),t.SHA)
        self.assertTrue(t.forms.corrected(self.trial))
        edits=t.edits(self.base)
        self.assertTrue(all(0x57d3d<=p<0x57ed7 or 0x5ad000<=p<p+len(x)<=0x5adc00
                            for p,x in edits))
        self.assertEqual(len(t.packet()),2048)
        self.assertEqual(sum(n for _,n in t.LABELS),32)
        self.assertEqual(t.packet()[1::2],bytes(1024))
        with self.assertRaises(ValueError):
            t.apply(self.trial)

    def test_settings(self):
        result=t.verify(t.ROOT/'strict',self.base,self.trial)
        self.assertEqual(set(result),set(t.ROUTES))
        self.assertEqual(sum(row['labels'] for row in result.values()),161)
        self.assertEqual(sum(row['redraws'] for row in result.values()),23)
        for row in result.values():
            self.assertEqual((row['states'],row['snapshots'],row['beam']),(2681,46,5092))
            self.assertEqual((row['max_beam_delta'],row['changed_beam_clocks']),(14,6))
