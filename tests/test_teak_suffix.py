import unittest
from tools import cumin,teak_suffix as s


class CompanyTitles(unittest.TestCase):
    def test_families(self):
        base=s.u.parent.read()
        trial=s.build(base)
        self.assertEqual(s.r.sha(trial),'789769e8b894678c495c5a70a7438b330c199d3ec0d01cbec22f4cb905e854fd')
        folder=s.ROOT/'789769e8'
        data=s.verify(folder,base,trial)
        self.assertEqual((data['settings'],data['combinations'],len(data['gaps'])),(14,28,19))
        self.assertEqual(s.render(folder,data),(folder/'index.html').read_text())

    def test_no_blank_tile_leak(self):
        name='WWWWWWWW'
        rel='selected/WWWWWWWW/05/board.png'
        s.proof.check_name(s.ROOT/'789769e8'/rel,name,label=s.title(name,5))
        with self.assertRaises(ValueError):
            s.proof.check_name(s.ROOT/'d38ba337'/rel,name,label=s.title(name,5))
