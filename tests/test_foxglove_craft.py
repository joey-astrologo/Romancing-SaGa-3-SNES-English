"""Cosmos upper-half workshop and Thomas conversations."""
import json
import unittest
from tools import foxglove_craft_check as c

t,u=c.t,c.u


class Artisan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=t.parent()
        cls.info=t.event(cls.parent)
        cls.cart=t.build(cls.parent)

    def test_slots_and_bitmap(self):
        self.assertEqual(c.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{
            0x521:(0x759828,0x759f21),0x522:(0x759f22,0x75a08d),0x523:(0x75a08e,0x75a0dd),
            0x524:(0x75a0de,0x75a111),0x525:(0x75a112,0x75a1e6),0x526:(0x75a1e7,0x75a3f2)})
        self.assertEqual(len(self.info['edits']),8)
        for event,(a,b)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(event)),(a&65535,0x75,b&65535))
            self.assertEqual(self.cart[b],0)
        self.assertEqual([(a,len(d))for a,d in self.info['edits'][-2:]],[(0x759828,3019),(0x71b015,378)])
        for pos,length in ((t.p.LOW,4096),(0x750000,0x9828),(0x75a3f3,0x5c0d),(0x3b61d8,0x190)):
            self.assertEqual(self.cart[pos:pos+length],self.parent[pos:pos+length])
        bits=self.cart[t.p.HIGH:t.p.HIGH+4096]
        marks={0x758000+i*8+j for i,b in enumerate(bits)for j in range(8)if b&(1<<j)}
        self.assertEqual(marks,set(self.info['marks']))
        self.assertEqual(len(marks),531)

    def test_reject_occupied(self):
        bad=bytearray(self.cart)
        bad[0x71b015]^=1
        with self.assertRaisesRegex(ValueError,'Changed craft layer'):
            c.verify(image=bad)
        with self.assertRaisesRegex(ValueError,'Expected empty Cosmos reader'):
            t.event(self.cart)
        source=bytearray(self.parent)
        source[0x3b622d]^=1
        with self.assertRaisesRegex(ValueError,'Wrong Japanese 65069'):
            t.source(source)

    def test_full_text_and_voices(self):
        self.assertEqual(sum(map(len,t.SCRIPTS.values())),9)
        self.assertEqual(set(t.source(self.parent)),set(range(8)))
        keys=self.info['pieces']
        for line,roles in ((65069,range(8)),(65237,(2,6,7)),(65259,(None,2,6,7))):
            self.assertEqual({i for n,i in keys if n==line},set(roles))
        self.assertEqual(t.FORMAL,{2:'Lord @,',7:'Lady @,',6:'@,'})
        self.assertEqual({i for i,rows in t.TOURS.items()if '@'in ''.join(rows)},{6})
        self.assertEqual(len(self.info['pauses']),7)

    def test_inputs(self):
        for key in u.ALL:
            base,trial=[u.inputs(key,en)[1]for en in (False,True)]
            self.assertEqual(len(base),len(trial))
            delta=[i for i,(a,b)in enumerate(zip(base,trial))if a!=b]
            self.assertEqual(delta,[28833,28834,28835,28843,28844,28845]if key=='busy2'else[])
            self.assertEqual(bool(u.setup(key)),key not in ('craft','guest'))
        self.assertEqual(u.inputs('no6',True)[1][28928:28931],bytes([5])*3)
        self.assertTrue(all(u.setup(key)[0xf4ca]==(b'\x01',b'\x11')for key in u.HIRE))
        self.assertEqual(u.setup('six6')[0xf319],(b'\x02',b'\x06'))

    def test_recordings(self):
        report=dict(sha=u.SHA,reader=c.probes(),proof=c.verify())
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=531))
        self.assertEqual(report['proof'],dict(pairs=25,ticks=50111,panels=77,marks=531))
        self.assertEqual(report,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((c.ROOT/'index.html').read_text(),c.gallery())

    def test_flax(self):
        from tools import flax
        folder=flax.FINAL/'workshop'
        trial=flax.read()
        control=flax.l.read()
        self.assertEqual(c.verify(folder,control=control,image=trial),
                         dict(pairs=25,ticks=50111,panels=77,marks=531))
        self.assertEqual((folder/'index.html').read_text(),c.gallery(folder))
        damaged=bytearray(control)
        damaged[t.p.HIGH]^=1
        with self.assertRaisesRegex(ValueError,'Changed craft layer'):
            c.verify(folder,control=damaged,image=trial)
