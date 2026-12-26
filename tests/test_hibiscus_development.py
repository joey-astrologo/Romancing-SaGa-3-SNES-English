import re
import unittest
from unittest.mock import patch

from tools import hibiscus_development as h, hibiscus_development_check as proof


class Development(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.redbud.read()
        cls.info=h.event(cls.base)
        cls.native,cls.labels=h.source(cls.base)
        cls.cart=h.build(cls.base)

    def test_direct_sources(self):
        self.assertEqual(h.r.sha(self.cart),h.SHA)
        self.assertEqual(len(self.labels),41)
        self.assertEqual(len(h.RECORDS),6)
        self.assertEqual(max(h.batch.width('Develop '+name)for name,_ in self.labels.values()),150)
        self.assertEqual(len(set(self.info['marks'])),739)
        self.assertEqual(h.q.validate_layer(h.q.p.read(),self.base,self.info),3026)
        with patch.object(h,'COMMANDS',('・Yes.',h.COMMANDS[1])):
            with self.assertRaisesRegex(ValueError,'Different development line'):
                h.source(self.base)

    def test_selector_branches(self):
        # Collapse each inline preview and recover all the native conditional
        # tests and item writes, including double-return guards at the end.
        from tools import event_rebuild
        calls={(int(e['id'],16),args[0]) for e in event_rebuild.extract(h.r.rom_bytes(),extended=True)
               for op,args,_ in e.get('ops',[])if op==-2 and args[0]in (0x932,0x934)}
        self.assertEqual(calls,{(0x931,0x932),(0x933,0x934)})
        for n,kind in h.GROUP.items():
            lo,hi=self.info['events'][n]
            self.assertEqual(self.cart[lo:lo+6],self.native[n][:6])
            self.assertEqual(self.cart[self.info['positions'][n]:hi],
                             self.native[n][self.native[n].index(h.h('272a1e')):])
            lo,hi=self.info['events'][n+1]
            expected=self.native[n+1]
            rows=list(re.finditer(rb'\x40\x00(.)',expected,re.S))
            start=0
            for i,row in enumerate(rows):
                item=row[1][0]
                at=self.info['assignments'][item]
                self.assertEqual(self.cart[at:at+3],row[0])
                before=expected[start:row.start()]
                if i<len(rows)-1:
                    self.assertEqual(self.cart[lo:at-1],before[:-1])
                    lo=at+self.cart[at-1]
                    self.assertEqual(self.cart[lo-1],0x2e)
                else:
                    fallbacks=set()
                    for gate in before.split(h.h('2e2e'))[:-1]:
                        self.assertEqual(self.cart[lo:lo+4],gate+b'\x4e')
                        fallbacks.add(lo+5+self.cart[lo+4])
                        lo+=5
                    self.assertEqual(lo,at)
                    self.assertEqual(len(fallbacks),1)
                    fallback=fallbacks.pop()
                    self.assertEqual(self.cart[fallback-1:fallback+2],h.h('2e4f40'))
                    self.assertEqual(self.cart[hi-3:hi],h.h('3a002e'))
                start=row.end()+1

    def test_overlaps(self):
        for addr in (0x3c6060,0x4da310,0x4dab70,h.g.home.slot(0x934),0x51aa82,0x51ab8e,h.q.HOOK):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with patch.object(h,'PARENT',h.r.sha(damaged)):
                with self.assertRaises(ValueError):
                    h.event(damaged)

    def test_purchases_and_retained_fallback(self):
        result=proof.verify()
        self.assertEqual((result['frames'],result['screens'],result['probes']),(90630,318,74184))
        visits=result['visits']
        self.assertEqual(len(visits),53)
        self.assertEqual(sum(bool(v['charged'])for v in visits),46)
        self.assertEqual({v['item']for v in visits if v['live']},{4,5})
        self.assertEqual(sum(v['live']for v in visits),6)


if __name__=='__main__':
    unittest.main()
