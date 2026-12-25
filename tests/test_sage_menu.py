"""Warehouse menu composition, tiles, transactions and release-independent control."""
import unittest
from tools import sage_menu as m


class Layout(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(dict((n,m.shop.latin.compose(n,m.shop.batch.FONT)[1])for n,_,_ in m.LAYOUT
                              if n!='Page'),{'Warehouse':57,'Inventory':52,'Store':30,'Retrieve':46})
        self.assertEqual(len(m.masks()),1024)
        self.assertEqual(m.masks()[1::2],bytes(512))
        self.assertEqual([m.LAYOUT[i][0]for i in (1,2,4,3)],[v[1]for v in m.LABELS.values()])
        self.assertEqual(len(m._banner(80,4)),48)
        self.assertEqual(m._banner(80,4)[::4],bytes([80,80,88,88,96,96,104,104,112,112,120,120]))

    def test_transfers(self):
        stock=bytearray(1280)
        stock[0x32a:0x332]=bytes([5,1,20,1,0,1,255,0])
        stock[0x3fa]=1
        for mode,f in [('store',1230),('withdraw',1335)]:
            m._transfer(stock,stock,mode,f-1)
            with self.assertRaisesRegex(ValueError,'item movement'):
                m._transfer(stock,stock,mode,f)
        m._transfer(stock,stock,'cancel',1400)
        bad=bytearray(stock)
        bad[0x330]=144
        bad[0x331]=1
        with self.assertRaisesRegex(ValueError,'item movement'):
            m._transfer(stock,bad,'withdraw',1335)
        bad[0x3fa]=0
        m._transfer(stock,bad,'withdraw',1335)


PAIRED=m.ROOT/'paired'


def metrics(test,results):
    test.assertEqual(tuple(results),m.MODES)
    for k,n in dict(states=11631,call=10716,beam=21736,panels=37,ppu=157).items():
        test.assertEqual(sum(q[k]for q in results.values()),n)
    test.assertEqual(sum(len(q['poses'])for q in results.values()),48)
    test.assertEqual(max(q['peak_clocks']for q in results.values()),4698)


@unittest.skipUnless((m.thyme.ALIGNED/'test.sfc').exists(),'Local aligned Thyme control')
class Warehouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.base()
        cls.image=m.apply(cls.base)

    def test_guarded_overlay(self):
        self.assertEqual(m.sources(),m.LABELS)
        self.assertEqual(m.r.sha(self.image),m.SHA)
        for pc,data in m.edits(self.base):
            self.assertTrue(0x59e53<=pc<pc+len(data)<=0x59f11
                            or any(p<=pc<pc+len(data)<=p+n for p,n in m.REGIONS))
            self.assertEqual(self.image[pc:pc+len(data)],data)
        self.assertEqual(self.image[0x59f11:0x5a643],self.base[0x59f11:0x5a643])
        self.assertEqual(self.image[0x65fcdd:0x660000],self.base[0x65fcdd:0x660000])
        self.assertEqual(self.image[0x65f600:0x65fa00],m.masks())

    def test_reject_collision(self):
        for off in (0x65f013,0x65f9ff,0x25f620,0x59e53,0x59e97,0x5a1ce,0x3dfcc1,
                    0x52e00,0x16a800,0x5ccf00,0x5e6a8,0x5f96c):
            with self.subTest(off=hex(off)),self.assertRaises(ValueError):
                altered=bytearray(self.base)
                altered[off]^=1
                m.edits(bytes(altered))
        with self.assertRaisesRegex(ValueError,'reference'):
            m.edits(bytes.fromhex('2255f665')+self.base[4:])
        with self.assertRaises(ValueError):
            m.edits(self.image)

    @unittest.skipUnless((PAIRED/'checks.json').exists(),'Local Warehouse recordings')
    def test_paired(self):
        result=m.verify(PAIRED,self.base,self.image)
        metrics(self,result)
        self.assertEqual(result['shields']['phase'][1230],[5,4])


TIMED=m.r.WORK/'sage/timed'
ALIGNED=m.r.WORK/'sage/aligned'


class Joined(unittest.TestCase):
    def compare(self,root,base_digest,trial_digest):
        control=(root/'no_menu.sfc').read_bytes()
        image=(root/'test.sfc').read_bytes()
        self.assertEqual(m.r.sha(control),base_digest)
        self.assertEqual(m.r.sha(image),trial_digest)
        folder=root/'warehouse'
        metrics(self,m.verify(folder,control,image))
        for mode in m.MODES:
            for side in ('control','trial'):
                self.assertEqual((folder/mode/side/'trace.tsv').read_bytes(),
                                 (PAIRED/mode/side/'trace.tsv').read_bytes())

    @unittest.skipUnless((TIMED/'warehouse/checks.json').exists(),'Timed Sage recordings')
    def test_timed(self):
        self.compare(TIMED,'f194dfb7c7a3de8d5ece3604cd71ce23cccdce1559d1d8d10195b0a505998ef7',
                     'b4da37d72c02ae6f1d7b7c0faa0833f6ad37a56e2db6e258e98da96ad900a111')

    @unittest.skipUnless((ALIGNED/'warehouse/checks.json').exists(),'Aligned Sage recordings')
    def test_aligned(self):
        self.compare(ALIGNED,'d61969cf988e8876edff2b3622df9c1c33ddd8e7a592275ade2dede9e8d1b214',
                     'ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1')
