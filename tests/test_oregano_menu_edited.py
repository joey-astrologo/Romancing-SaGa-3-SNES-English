import unittest
from tools import oregano_menu_edited as e


class CaptainNames(unittest.TestCase):
    def test_choice(self):
        first,_,last=e.foreground('WWWWWWWW','inline')
        self.assertEqual([x for x in range(66,142)if x not in {i for i,_ in first}],
                         [74,83,92,101,110,119,128,137,138,139,140,141])
        self.assertEqual(max(x for x,y in last),147)
        self.assertEqual(max(x for x,y in list(e.foreground('WWWWWWWW','alone'))[-1]),196)
        with self.assertRaises(ValueError):
            e.apply(b'wrong parent')

    @unittest.skipUnless((e.ROOT/'aligned/campaign/trace.tsv').exists(),'Local Snes9x keyboard captures')
    def test_archived_study(self):
        result=e.verify(e.ROOT/'aligned',e.v.apply(e.v.rosemary.read()))
        self.assertEqual(result['names'],8)
        self.assertTrue(result['changed_idle_phase']['inline'])
        self.assertEqual(e.verify_campaign(e.ROOT/'aligned'),51630)
