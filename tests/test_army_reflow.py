import unittest
from tools import army_reflow as flow, cleome as c


class Reflow(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual([c.t.available(i)for i in (6,7,8,9)],[86,100,112,128])
        self.assertEqual(flow.groups('a$24b$3a$40$24c$2fd'),[['a','b'],['c'],['d']])
        self.assertIsNone(flow.fit(['For Matriarch\'s sake,','give up already!'],[86,112]))

    def test_trial(self):
        t=c.t
        cart=flow.trial()
        hashes=c.SHA,t.r.sha(cart)
        items=flow.extra(cart,t.src.roster(cart))
        self.assertEqual(set(items),{106,111,112,119,120,202,214,221})
        masks=t.placements(cart,items,overhang=items)
        self.assertEqual(len(masks),19)
        shifts={pc+0xc00000:s for _,run,_,s,_ in masks.values() for pc in run}
        states=c.samples('wrapped',411,shifts,hashes)
        c.verify_masks(c.folders('wrapped',hashes=hashes),states,t.schedule(items),masks)
