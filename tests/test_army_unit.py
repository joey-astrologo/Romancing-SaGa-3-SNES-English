import unittest
from tools import amaryllis as m


class UnitReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.unit.trial()

    def test_steam_and_controls(self):
        u=m.unit
        self.assertEqual(self.cart,m.read())
        self.assertEqual(self.cart[0x3dc000:0x3dd929],m.r.rom_bytes()[0x3dc000:0x3dd929])
        roster=u.a.src.roster(self.cart)
        self.assertEqual(set(u.samples('show')),{15,52,53,114})
        for i,lines in u.COPY.items():
            self.assertNotIn(i,u.a.src.LOCAL)
            text=u.a.src.TAG.sub(' ',roster[i]['target'])
            self.assertEqual(' '.join(text.split()),' '.join(["'s" if i==114 else "'s unit",*lines]))

    def test_captures(self):
        proof=m.verify(self.cart)
        self.assertEqual(sum(proof['samples'].values()),5025)
        self.assertEqual(proof['pictures'],60)
        self.assertEqual(sum(proof['earlier'].values()),30905)

    def test_match_guard(self):
        before=m.unit.t.m.ROOT/m.base.SHA[:8]/'matrix'/'trace.tsv'
        after=m.unit.t.m.ROOT/m.SHA[:8]/'matrix'/'trace.tsv'
        data=after.read_bytes()
        broken=data.replace(b'01f37e 95d7',b'01f37e 95d8',1)
        with self.assertRaises(ValueError):
            m.matchup(before.read_bytes(),broken)
