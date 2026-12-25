"""Real recordings of the combined wallet, sisters and time card."""
import unittest
from tools import catalpa as c


class Catalpa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=c.ROOT/'funds'
        cls.image=c.build()

    def test_layers(self):
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Magnolia'):
            c.combine(self.image)
        with self.assertRaisesRegex(ValueError,'Wrong Funds'):
            c.check_digits(self.root,(c.g.TRIAL/'test.sfc').read_bytes())

    def test_controller(self):
        result=c.verify_palace(self.root,self.image)
        self.assertEqual(result['routing'],dict(slots=3072,prior=1662,current=265,samples=229379))
        v=result['controller']
        self.assertEqual((v['field'],v['boss']),(24851,6684))
        self.assertEqual(v['trial']['pauses'],[[73978,74000],[74038,74200]])
        self.assertEqual(len(result['edits']),12)

    def test_all_edits(self):
        edits=c.names(self.root)
        self.assertEqual(len(edits),42)
        margins={k:min(b-a for a,b in v['stop']['pauses']) for k,v in edits.items()}
        self.assertEqual(min(margins.values()),17)
        self.assertEqual({k for k,n in margins.items() if n==17},{'1-WWWWWWWW','2-WWWWWWWW'})
        self.assertEqual({s['upper'] for v in edits.values() for s in v['sisters']},{64,72})
        self.assertTrue(all(s['gaps']==[5,5] for v in edits.values() for s in v['sisters'][:1]))

    def test_missed_input(self):
        scene=c.scene
        rows,_=scene.read(self.root/'edit1-WWWWWWWW',c.SHA,assisted=True)
        info=scene.compile_event(scene.SOURCE.read_bytes())
        for stop in (74000,74200):
            with self.assertRaisesRegex(ValueError,'Changed input response'):
                scene.speech([v for v in rows if int(v[0])!=stop],info,1,'WWWWWWWW')

    def test_forest_and_wallet(self):
        v=c.check_digits(self.root,self.image)
        self.assertEqual(v['values'][9:12],(9999,10000,0))
        self.assertEqual((v['snapshots'],v['room_phases']),(90,7))

    def test_wallet_tiles(self):
        with self.assertRaisesRegex(ValueError,'Changed skills vram'):
            c.m.s.menu_results(self.root,self.image,candidate=c.SHA)
        v=c.check_menus(self.root,self.image)
        self.assertEqual(sum(x['frames'] for x in v.values()),1012)
        self.assertEqual(sum(x['states'] for x in v.values()),7623)

    def test_saves(self):
        v=c.m.s.safety(self.root/'safety',self.image,audience='katarina')
        self.assertEqual(v['routing']['audience_marks'],265)
        self.assertEqual(v['saves']['reloads'],27)
        self.assertEqual(v['player']['imports'],6)

    def test_spells(self):
        w=c.m.wide
        v=w.spell_checks(self.root/'spells',w.CART.read_bytes(),self.image,candidate=c.SHA)
        self.assertEqual((v['count'],v['casts'],v['pairs']),(42,57,116))

    def test_keyboard(self):
        v=c.m.s.check_camp(self.root,self.image)
        self.assertEqual(v['joins'],64)
        self.assertEqual(sum(x['screens'] for x in v['routes'].values()),238)

    def test_army_and_battle_items(self):
        v=c.m.campaign_results(self.root,self.image,candidate=c.SHA)
        self.assertEqual(len(v['items']),8)
        self.assertEqual(v['routes']['army'],19700)
