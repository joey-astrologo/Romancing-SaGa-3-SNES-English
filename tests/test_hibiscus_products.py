import unittest
from unittest.mock import patch
from tools import hibiscus_products as h,hibiscus_products_check as proof


class Deliveries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=h.base.read()
        cls.info=h.event(cls.a)

    def test_sources(self):
        self.assertEqual(h.RECORDS,(53655,53680))
        self.assertEqual(h.r.sha(h.build(self.a)),h.SHA)
        self.assertEqual(len(self.info['marks']),222)
        self.assertEqual(len(self.info['positions']),43)
        self.assertEqual(self.info['labels'][5],('Faerie Stone',3))
        self.assertEqual(self.info['labels'][4],('Depetrifier',4))
        self.assertEqual(max(h.batch.width(label+'!')for label,_ in self.info['labels'].values()),108)
        with patch.object(h,'PREFIX','You completed'):
            with self.assertRaisesRegex(ValueError,'completion text'):
                h.source(self.a)

    def test_all_dispatches(self):
        raw,_=h.source(self.a)
        for n,kind,lo,_ in h.SITES:
            script=dict(self.info['edits'])[lo]
            self.assertEqual(script[:30],raw[n][:30])
            self.assertEqual(script[-18:],raw[n][43:]+b'\0')
            targets=set(h.d.run.SERIES[kind])|{h.SPECIAL[kind]}
            for item in range(255):
                pcs=list(proof.progress(self.info,kind,item))
                seen=set(pcs).intersection(self.info['positions'].values())
                self.assertEqual(seen,{self.info['positions'][item]}if item in targets else set())
                self.assertEqual(any(script[pc-lo]==0x3a for pc in pcs),item not in targets)

    def test_outcomes(self):
        case=h.run.Case(59,180,1)
        self.assertEqual(h.run.active(case),[('weapon',59)])
        old=bytearray(65536)
        old[0xf4cc:0xf4cf]=bytes(case)
        new=bytearray(old)
        new[0xf4cc]=255
        new[0xf4dc]=128
        new[0xf36a+59]=2
        proof.outcome(case,old,new)
        for i in (0xf36a+59,0xf4cd,0xf4dc,0xf31c):
            wrong=bytearray(new)
            wrong[i]^=1
            with self.assertRaises(ValueError):
                proof.outcome(case,old,wrong)
