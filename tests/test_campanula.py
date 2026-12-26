"""Five-cell sword commands on the Thomas, Khalid, Sarah and Ellen tapes."""
import json
import unittest

from tools import campanula_order as patch, campanula_check as q

u,r=q.u,q.r


class Campanula(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=u.parent.read()
        cls.cart=patch.apply(cls.base)

    def test_build(self):
        self.assertEqual(r.sha(self.base),u.parent.SHA)
        self.assertEqual(r.sha(self.cart),q.SHA)
        self.assertEqual(self.cart,(q.ROOT/'test.sfc').read_bytes())
        pieces=patch.edits(self.base)
        self.assertEqual((len(pieces),sum(len(raw)for a,raw in pieces)),(17,1335))
        for lo,hi in ((0x410000,0x413c00),(0x3d0000,0x3e0000),(0x2d6200,0x2d6270),(0x2380b,0x23817)):
            self.assertEqual(self.base[lo:hi],self.cart[lo:hi])

    def test_refuse_overlap(self):
        for pc in (0x68c2d8,0x28c2e5,0x2d6290,0x2d6310,0x19e519,0x68c27c,0x6a9a00,0x6d821a,0x3d2874):
            image=bytearray(self.base)
            image[pc]^=1
            with self.assertRaises(ValueError,msg=hex(pc)):
                patch.edits(bytes(image))
        for value in ('5cb062ed','af009a6a','22eadf6a5cdac268'):
            image=bytearray(self.base)
            raw=bytes.fromhex(value)
            image[0x7d5000:0x7d5000+len(raw)]=raw
            with self.assertRaises(ValueError,msg=value):
                patch.edits(bytes(image))

    def test_dispatch_targets(self):
        self.assertEqual(self.cart[0x2d6270+32:0x2d6270+55],self.base[0x19e503:0x19e51a])
        self.assertEqual(self.cart[0x2d62a3:0x2d62a7],bytes.fromhex('5c14816d'))
        for pc,target in ((0x68c208,0x68c27b),(0x68c20e,0x68c277),(0x68c27d,0x68c282),
                          (0x68c2de,0x68c2ac),(0x68c2e0,0x68c300),(0x68c2e4,0x68c2cb),
                          (0x6a9b83,0x6a9b98),(0x6a9b8f,0x6a9ba9),(0x6a9b94,0x6a9ba9),
                          (0x6a9b96,0x6a9ba4),(0x6a9ba2,0x6a9ba9)):
            offset=int.from_bytes(self.cart[pc+1:pc+2],'little',signed=True)
            self.assertEqual(pc+2+offset,target,hex(pc))

    def test_hold_failed_prototypes(self):
        base=u.parent.FINAL/'routes/khalid'
        wrong=(u.ROOT/'khalid1.field').read_bytes().splitlines()
        expected=(base/'field.tsv').read_bytes().splitlines()
        changed=next(x for x,y in zip(wrong,expected)if x!=y)
        self.assertEqual(changed.split()[0],b'52746')
        earlier=u.ROOT/'confirmed/trial/cold'
        control=(q.ROOT/'base/cold/field.tsv').read_bytes().splitlines()
        b=(earlier/'field.tsv').read_bytes().splitlines()
        self.assertEqual(next(i for i,(x,y)in enumerate(zip(control,b))if x!=y),16055)
        self.assertEqual(next(i for i,(x,y)in enumerate(zip(control,b))if x.split()[12]!=y.split()[12]),80950)
        with self.assertRaisesRegex(ValueError,'80950'):
            q.fields((q.ROOT/'base/cold',earlier),0,u.WINDOWS)

    def test_khalid(self):
        earlier=u.parent.FINAL/'routes/khalid'
        latest=q.ROOT/'khalid'
        self.assertEqual((latest/'sha256.txt').read_text().strip(),q.SHA)
        self.assertEqual({p.name for p in latest.iterdir()},{p.name for p in earlier.iterdir()})
        for path in earlier.iterdir():
            if path.name!='sha256.txt':
                self.assertEqual(r.sha(path.read_bytes()),r.sha((latest/path.name).read_bytes()),path.name)

    def test_controller_and_assisted(self):
        report=q.verify(q.ROOT,self.base,self.cart)
        self.assertEqual(json.loads((q.ROOT/'results.json').read_text()),report)
        self.assertEqual((q.ROOT/'index.html').read_text(),q.render(q.ROOT,report))
        self.assertEqual((q.ROOT/'base/cold/field.tsv').read_bytes(),
                         (u.parent.FINAL/'battle/trial/cold/field.tsv').read_bytes())
        self.assertEqual([report[k]for k in ('journey','ordinary_lists','changed_ram','video','changed_video')],
                         [169771,18,529,2455,1382])
        draws=report['draws']
        self.assertEqual(sum(t['requests']for t in draws.values()),123)
        self.assertEqual(sum(t['translated']for t in draws.values()),16)
        for key in ('street','passlist','knee','aim','aimtwo','aimthree','feint','matador'):
            self.assertNotIn(key,draws['initial']['clock_shifts'])
