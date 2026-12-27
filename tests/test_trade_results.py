import unittest
from tools import wisteria as a


class TradeResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.results.trial()

    def test_build(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        rows=a.tests.inventory(self.cart)
        self.assertEqual(sum(k=='Message' and src=='Empty' for k,_,_,_,src in rows),18)
        self.assertEqual(sum(k=='Message' and not src.startswith(('Empty','Review')) for k,_,_,_,src in rows),482)

    def test_sources(self):
        labels=a.results.messages()
        self.assertEqual(len(labels),48)
        self.assertEqual(labels[71][1],'system 1332')
        self.assertEqual(labels[74][1],'system 1331')
        self.assertEqual(labels[317][0],'This will cut ties with partners.')
        self.assertEqual(labels[82][0],'You acquired:')
        for i in a.tests.NEWS:
            first,last=a.tests.lines(labels[i][0],i)
            self.assertEqual(' '.join(filter(None,(first,last))),labels[i][0])

    def test_replays(self):
        proof=a.tests.verify(self.cart)
        self.assertEqual(proof['news'],20)
        self.assertEqual(proof['samples'],dict(purchase=27,news=66,partners=6,funding=0))

    def test_damage(self):
        for addr in (0x6c9160,0x6c9180,0x6c6240+2*82,0x6c6240+2*320):
            bad=bytearray(self.cart)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                a.tests.inventory(bytes(bad))

    def test_balance(self):
        before,after=[a.r.read_trace(a.results.folder(c,'purchase'))for c in (a.base.read(),self.cart)]
        for value in ('439942','00601056','00151516','00020400'):
            bad=[(i,k,v.replace(value,'0'))for i,k,v in after]
            with self.assertRaises(ValueError):
                a.tests.compare(before,bad,'purchase')
