import unittest
from tools import cumin_items as items


class CuminItems(unittest.TestCase):
    def test_clock_guards(self):
        old=['9994 FEAADA 3571552884','9994 FEB585 3571554256']
        current=['9994 FEAADA 3571552876',old[1]]
        raw=['9994 ED6070 3571552876']
        self.assertEqual(items.clocks('balm',old,current,raw),1)
        for lines,evidence in [(current,[]),(current,old[:1]),(current[:-1],raw),
                               ([current[0],'9994 FEB585 3571554254'],raw)]:
            with self.assertRaises(ValueError):
                items.clocks('balm',old,lines,evidence)

    def test_recordings(self):
        data=items.verify()
        self.assertEqual(sum(data['entries'].values()),17)
        self.assertEqual(sum(v['frames']for v in data['items'].values()),31)
        self.assertEqual(sum(v['data_files']for v in data['items'].values()),988)
        self.assertEqual(set(data['menus']),{'skills','spells','wide'})
        self.assertTrue(data['names']['joins'])
        self.assertEqual(data['guest']['sha256'],items.c.SHA)
