import json
import unittest
from tools import quince_check as c, azalea_routes

q=c.q


class Quince(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.p.read()

    def test_mesen_and_replay(self):
        result=c.verify()
        self.assertEqual(result,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual(c.report(result),(c.ROOT/'index.html').read_text())
        self.assertEqual(result['help'],dict(routes=14,screens=84,frames=27720))
        self.assertEqual(result['cold'],87180)
        self.assertEqual(result['samples'],[74184]*3)

    def test_free_space(self):
        available=q.free(self.base)
        self.assertEqual(sum(b-a for a,b in available),41504)
        self.assertTrue(all(a%8==b%8==0 and q.FIRST<=a<b<=q.STOP for a,b in available))
        for pc in q.references(self.base):
            self.assertFalse(any(a-8<=pc<b+8 for a,b in available))
        for pc in [q.FIRST-1,available[0][1],q.STOP]:
            with self.assertRaisesRegex(ValueError,'Invalid new marker'):
                q.edits(self.base,[pc])
        with self.assertRaisesRegex(ValueError,'Repeated new marker'):
            q.edits(self.base,[q.FIRST,q.FIRST])
        bits=dict(q.edits(self.base,[q.FIRST,q.STOP-1]))[q.TABLE]
        self.assertEqual(bits,b'\x01'+bytes(q.SIZE-2)+b'\x80')

    def test_guard_against_mixed_sources(self):
        for addr,message in [(q.FIRST,'4D was modified'),(0x410002,'Active script'),
                             (0x140100,'Reserved Quince address')]:
            copy=bytearray(self.base)
            if addr==0x140100:
                copy[addr:addr+4]=q.h('af20a151')
            elif addr==0x410002:
                copy[addr]=0x4d
            else:
                copy[addr]^=1
            with self.assertRaisesRegex(ValueError,message):
                q.free(copy)

    def test_selector_plus_consumed_byte(self):
        old=azalea_routes.evidence(q.p.FINAL/'safety/routing',q.PARENT)
        old['markers4d/routes.bin']=b'0'*65536
        info=dict(events={0x510:(q.FIRST,q.FIRST+100)},marks=[q.FIRST,q.FIRST+99])
        updated,n=azalea_routes.expected(old,[info])
        self.assertEqual(n,1)
        self.assertEqual(updated['markers4d/routes.bin'][0x5800:0x5864],b'1'+b'0'*98+b'1')
        self.assertEqual(updated['selector/lookups.tsv'].splitlines()[0x510],b'510\t4D\t5800\t5864\t1')
        for edit in [dict(info,marks=[q.FIRST-1]),dict(info,marks=[q.FIRST]*2),
                     dict(info,events={0x510:(q.FIRST-1,q.FIRST+100)})]:
            with self.assertRaises(ValueError):
                azalea_routes.expected(old,[edit])

    def test_plain_layer_rejects_broken_payload(self):
        from tools import pidona_order as order
        parent=q.build(self.base)
        info=order.event(parent)
        self.assertEqual(q.validate_layer(self.base,parent,info),3836)
        for address in (q.TABLE,q.FIRST,q.p.w.w.f.slot(0x510)):
            writes=dict(info['edits'])
            data=writes[address]
            writes[address]=data[:-1]+bytes([data[-1]^1])
            with self.assertRaises(ValueError):
                q.validate_layer(self.base,parent,dict(info,edits=list(writes.items())))
        with self.assertRaisesRegex(ValueError,'Unrelated edits'):
            q.validate_layer(self.base,parent,dict(info,edits=info['edits']+[(0,b'x')]))
