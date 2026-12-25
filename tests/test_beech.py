"""Beech integrated private cartridge and controller regressions."""
import unittest
from tools import beech as b, magnolia_center as titles


class Beech(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=b.build()
        cls.root=b.TRIAL

    def test_assembly(self):
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        self.assertEqual(self.image,(self.root/'palace/test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Expected portrait'):
            b.centered(self.image)

    def test_cutoff(self):
        rows=titles.m.audit()
        self.assertEqual(set(titles.selection(rows)),set(titles.LABELS))
        self.assertEqual(len(rows)-len(titles.LABELS),28)
        for k,delta in enumerate((9,10,-9,-10)):
            self.assertEqual(bool(titles.selection({k:dict(left=20,right=20+delta,mark=70)})),abs(delta)>=10)
        for k in (0xc8,0xc6):
            v=rows[k]
            new=titles.m.measure(self.root/f'spells/assisted/{k:02x}/speech.png',v['name'])
            self.assertEqual((new['left'],new['right']),(36,37) if k==0xc8 else (36,31))

    def test_matrix(self):
        self.assertEqual(b.check_spells(self.root/'spells',self.image),
                         dict(count=116,casts=57,files=1663,slots=5,changed=38))

    def test_farewell(self):
        v=b.farewell(self.root/'palace',self.image,candidate=b.FINAL)
        self.assertEqual(v['routing']['current'],318)
        self.assertEqual(len(v['branches']),3)
        self.assertEqual(len(v['edits']),18)
        self.assertEqual(v['controller']['field'],24851)

    def test_setup(self):
        v=b.check_setup(self.root/'setup',self.image)
        self.assertEqual((v['pictures'],v['snapshots'],v['transition']),(135,45,26))

    def test_campaign(self):
        v=b.c.m.campaign_results(self.root/'palace',self.image,candidate=b.FINAL)
        self.assertEqual(v['routes']['army'],19700)
        self.assertEqual(len(v['items']),8)
        self.assertEqual(b.camp(self.root,self.image),dict(screens=238,joins=64))

    def test_menus(self):
        rows=b.c.check_menus(self.root,self.image,candidate=b.FINAL)
        self.assertEqual(sum(v['frames']for v in rows.values()),1012)

    def test_wallet(self):
        v=b.wallet(self.root,self.image)
        self.assertEqual([row['return_delta']for row in v['forest']],[0]*8)
        self.assertEqual(sum(row['frames'] for row in v['forest']),54517)
        with self.assertRaisesRegex(ValueError,'Different forest state 7'):
            b.c.check_digits(self.root,self.image,candidate=b.FINAL)

    def test_followup(self):
        v=b.roaming(self.root/'exits')['timing']
        self.assertEqual(v,dict(pairs=120,before=75,after=70,earlier=47,later=59,same=0,
                                neither=14,capped_delta_frames=1626))

    def test_saves(self):
        v=b.c.m.s.safety(self.root/'safety',self.image,audience='farewell')
        self.assertEqual(v['saves']['reloads'],27)
        self.assertEqual(v['routing']['audience_marks'],318)
        self.assertEqual(v['routing']['slots'],3072)
        self.assertEqual(v['player']['imports'],6)
