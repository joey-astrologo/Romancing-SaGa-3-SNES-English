from unittest import TestCase
from tools import inn_party as t


class InnParty(TestCase):
    def test_default_layout(self):
        self.assertEqual(t.r.sha(t.inn.build(t.inn.SOURCE.read_bytes())),t.inn.VERSIONS['wide'])

    def test_party(self):
        v=t.verify()
        self.assertEqual(sum(x['frames'] for x in v.values()),27398)
        self.assertEqual(v['cold']['balance'],[2100,2100])
        self.assertEqual(v['hurt']['balance'],[2,2])
        self.assertEqual(v['spent']['balance'],[2,0])
        self.assertEqual(v['spent']['wp'],[1,26])
        self.assertEqual(v['short']['release'],22769)
        self.assertEqual(v['price24']['pixels']['wide'],1283)

    def test_swapped_quote_or_layout(self):
        for name,layout in [('cold','wide'),('price24','original')]:
            with self.assertRaisesRegex(ValueError,'quote pixels'):
                t.ink(t.ROOT/'base/price24',t.ROOT/'wide'/name,layout,'price24')

    def test_payment_fixture(self):
        with self.assertRaisesRegex(ValueError,'party, payment'):
            t.read(t.ROOT/'wide/hurt',t.inn.VERSIONS['wide'],'spent')
