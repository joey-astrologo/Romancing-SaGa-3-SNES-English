import unittest
from unittest.mock import patch

from tools import hibiscus_policy as h,hibiscus_policy_check as proof


class CouncilChoices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.parent()
        cls.info=h.event(cls.base)
        cls.cart=h.build(cls.base)

    def test_placement_and_sources(self):
        self.assertEqual(h.r.sha(self.cart),h.SHA)
        self.assertEqual(len(h.RECORDS),32)
        self.assertEqual(len(set(self.info['marks'])),163)
        self.assertEqual(set(self.info['positions']),set(h.RECORDS))
        self.assertEqual(set(self.info['events']),set(h.NATIVE))
        self.assertEqual(h.LABELS[54892],'・Pricy')
        self.assertEqual(h.LABELS[55404],'・10 million')
        with patch.object(h,'HELP',(*h.HELP[:2],'Select a donation.')):
            with self.assertRaisesRegex(ValueError,'Steam wording'):
                h.source(self.base)
        for pos in self.info['marks']:
            i,bit=divmod(pos-h.q.FIRST,8)
            self.assertTrue(self.cart[h.q.TABLE+i]&(1<<bit))
            self.assertIn(self.cart[pos],range(0x50,0x60))
        for event,(start,stop)in self.info['events'].items():
            self.assertEqual(self.cart[stop],0)
            self.assertEqual(h.g.engine.event_direct.SLOT.unpack_from(self.cart,h.g.home.slot(event)),
                             (start&65535,0x4d,stop&65535))

    def test_branch_gates_and_costs(self):
        for event in (0x944,0x945,0x946):
            rows=h.GROUPS[event]
            for (n,a,_),(following,_,_) in zip(rows[:3],rows[1:4]):
                loc=self.info['positions'][n]
                before=self.base[0x3c0000+a-6:0x3c0000+a]
                gate=self.cart[loc-6:loc]
                self.assertEqual(gate[:4]+gate[5:],before[:4]+before[5:])
                self.assertEqual(gate[3],0x4e)
                self.assertEqual(loc-1+gate[4],self.info['positions'][following]-(6 if following in h.TOWNS else 1))
        # Preserve both original uses of 9,994,390, including the unchanged debit helper.
        amount=(9994390).to_bytes(4,'little')
        for data in (self.base,self.cart):
            self.assertEqual(data[0x3c68db:0x3c6964].count(amount),2)
        lo,hi=self.info['events'][0x94b]
        self.assertEqual(self.cart[lo:hi].count(amount),1)
        self.assertEqual(self.base[0x3c6336:0x3c6a2d],self.cart[0x3c6336:0x3c6a2d])

    def test_guard(self):
        for addr in (h.g.home.slot(0x93d),h.FIRST,0x3c6445,h.q.HOOK,0x51a669):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with patch.object(h,'PARENT',h.r.sha(damaged)):
                with self.assertRaises(ValueError):
                    h.event(damaged)

    def test_recorded_routes(self):
        result=proof.verify()
        self.assertEqual((result['frames'],result['screens'],result['probes']),(131640,552,74184))
        self.assertEqual((len(result['visits']),len(result['taps'])),(74,10))
        self.assertEqual(sum(bool(v['charged'])for v in result['visits']),39)
        totals={v['name']:v['after']for v in result['visits']}
        self.assertEqual([totals[f'full-limit{i}']for i in range(9994389,9994392)],[9994389,0,1])
        self.assertEqual(totals['full-pay0'],40005610)
        self.assertEqual([totals[f'{group}-pay2']for group in ('low','average','full')],
                         [49700000,47000000,20000000])
