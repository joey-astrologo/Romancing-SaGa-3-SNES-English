import unittest
from unittest.mock import patch
from tools import cumin as c,cumin_checks as proof


class Cumin(unittest.TestCase):
    def test_composition(self):
        images=c.images()
        self.assertEqual(len(set(images.values())),5)
        self.assertEqual({key:c.r.sha(data)for key,data in images.items()},c.HASHES)
        self.assertTrue(all(len(data)==8388608 for data in images.values()))

    def test_wrong_placement_and_mixed_images(self):
        image=bytearray(c.read('no_army'))
        image[c.orders.SLOTS]^=1
        with self.assertRaisesRegex(ValueError,'award area'):
            c.army(image)
        with patch.dict(c.HASHES,test=c.HASHES['no_home']),self.assertRaisesRegex(ValueError,'Changed Cumin image'):
            c.read()

    def test_report_guards(self):
        with self.assertRaisesRegex(ValueError,'Missing link'):
            proof.validate('<img src="missing-picture.png">')
        with self.assertRaisesRegex(ValueError,'Missing link'):
            proof.validate('<a href="#missing">')
        with self.assertRaisesRegex(ValueError,'Different Cumin'):
            proof.gallery(dict(sha256=c.SHA,controls=dict(c.HASHES,no_home=c.SHA)))

    @unittest.skipUnless((c.FINAL/'results.json').exists(),'Needs private Cumin recordings')
    def test_joint_playback(self):
        data=proof.run()
        self.assertEqual(data['army_samples'],19700)
        self.assertEqual(data['army'],dict(assisted=10910,phase=3080,pictures=26,default=49130,luna=49701))
        self.assertEqual(data['home']['doors'],dict(cases=19,windows=54,presses=54))
        self.assertEqual(data['home']['cpu'],dict(earlier=9225,new=15,rejected=54))
        self.assertEqual(data['home']['switches'],1904)
        self.assertEqual(data['home']['routes'],dict(thomas=137415,pictures=68,clue=4,quest_pictures=46))
        cases=data['pub']['cases']
        self.assertEqual(len(cases),12)
        self.assertEqual(sum(v['windows'] for v in cases.values()),66)
        self.assertEqual(sum(v['pictures'] for v in cases.values()),152)
        for key,n in [('ram',181965),('samples',17025),('visible',3525),('stack_only',41656)]:
            self.assertEqual(sum(data['targets'][k][key] for k in c.targets.HEROES),n)
