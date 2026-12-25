"""Check the combined branch coverage and event bookkeeping."""
import unittest

from tools import myules as m, story_map, rowan_build


class CombinedMyules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.first.SOURCE.read_bytes()
        cls.image=m.build(cls.base)

    def test_reproducible_both_orders(self):
        reverse=self.base
        for part in reversed(m.PARTS):
            reverse=m.catalpa.add_scene(reverse,self.base,part)[0]
        self.assertEqual(reverse,self.image)
        self.assertEqual(m.r.sha(reverse),m.SHA)

    def test_mirrors_and_sentinels(self):
        info=m.scenes(self.base)
        self.assertEqual(len(info['bits']),2023)
        self.assertEqual(len(info['marks']),191)
        self.assertEqual(info['events'][0x4cd][1],info['events'][0x4d1][0])
        self.assertTrue(all(self.image[end]==0 for n,(_,end)in info['events'].items()if n!=0x4cd))
        for n,(start,end) in info['events'].items():
            ptr=m.first.g.f.TABLE+5*n
            self.assertEqual(m.first.a.event_direct.SLOT.unpack_from(self.image,ptr),
                             (start&65535,0x53,end&65535))

    def test_shared_records_count_once(self):
        core=story_map.script_progress.translated(rowan_build.build())
        old=story_map.ledger(core,True,'gate')
        new=story_map.ledger(core,True,'myules')
        self.assertEqual((len(old),len(new)),(282,298))
        self.assertEqual({k:new[k]for k in old},old)
        self.assertEqual({n for k in new.keys()-old.keys()for n in new[k]},set(m.scenes(self.base)['events']))
        self.assertEqual(new[18008],(0x8d5,))
        self.assertEqual(new[18039],(0x8d7,))
        self.assertEqual(new[58338],(0x4d1,))

    @unittest.skipUnless((m.ROOT/'results.json').exists(),'Private controller captures')
    def test_recordings(self):
        report=m.verify()
        self.assertEqual((report['frames'],report['pictures'],len(report['records'])),(81280,123,57))
        self.assertEqual(report['routing'],dict(slots=3072,bank53=2023,bank55=391,samples=229379))

    def test_bypass_must_be_8be(self):
        left=['20135','8BE','05F','328','328','FC47AF','47D7','1','0']
        right=left[:5]+['535904','593A','1','0']
        m.match_route([left],[right],'second','0',[],[])
        right[5]='535905'
        with self.assertRaisesRegex(ValueError,'wrong script'):
            m.match_route([left],[right],'second','0',[],[])
