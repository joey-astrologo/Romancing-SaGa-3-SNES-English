from unittest import TestCase, skipUnless
from unittest.mock import patch

from tools import thyme_castle as c


class CastleGuests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base,cls.trial=c.images()
        cls.info=c.event(cls.base)

    def test_boundaries(self):
        self.assertEqual(self.info['events'],{0x4da:(0x533190,0x533264),0x4db:(0x5366d0,0x5367b7)})
        for ev,(lo,hi)in self.info['events'].items():
            self.assertEqual(self.trial[c.g.f.TABLE+5*ev:c.g.f.TABLE+5*ev+5],c.prev.castle.slot_data(lo,hi))
        self.assertEqual(self.trial[0x533190:0x533190+95],self.base[0x3b4d44:0x3b4da3])
        self.assertEqual(self.trial[0x533264-33:0x533264],self.base[0x3b4dc9:0x3b4dea])
        self.assertEqual(self.trial[0x5366d0:0x5366e4],self.base[0x3b4dea:0x3b4dfe])
        self.assertEqual(self.trial[0x5366e4:0x5366e8],bytes.fromhex('33b0124e'))
        self.assertEqual(self.trial[0x5367b7-35:0x5367b7],self.base[0x3b4e23:0x3b4e46])
        for lo,hi in ((0x3b4d44,0x3b4e59),(0x427796,0x427912),(0x538400,0x538a10),
                      (0x5d6200,0x5d66d0),(c.g.f.TABLE+5*0x4dc,c.g.f.TABLE+5*0x4de)):
            self.assertEqual(self.trial[lo:hi],self.base[lo:hi])

    def test_marker_bitmap(self):
        changed={0x530000+8*i+j for i,(a,b)in enumerate(zip(self.base[0x540000:0x542000],
                 self.trial[0x540000:0x542000]))for j in range(8)if (a^b)&1<<j}
        self.assertEqual(len(changed),53)
        self.assertEqual(changed,set(self.info['marks']))
        self.assertTrue(all(self.trial[p]==0x2c for p in self.info['waits'].values()))
        self.assertEqual(len(set(self.info['waits'].values())),5)

    def test_live_name(self):
        pc=self.info['name']
        self.assertEqual(pc,0x536793)
        self.assertEqual(self.trial[pc-2:pc+2],bytes.fromhex('4a06242c'))
        self.assertEqual(self.trial[0x5d7b10:0x5d7b14],bytes.fromhex('b7679367'))
        self.assertEqual(self.trial[0x5d7b20:0x5d7be0],c.a.name_window.default_masks('Monika.',c.a.batch.FONT,3))
        self.assertEqual(self.trial[0x5d60b0:0x5d60b4],bytes.fromhex('5c607a5d'))
        self.assertEqual(self.trial[0x5d60e1:0x5d60e5],bytes.fromhex('5ce07a5d'))

    def test_source(self):
        self.assertEqual(set(c.source()),{45770,45839,45855,45893})
        for label in c.LAYOUT:
            with self.subTest(label=label),patch.dict(c.LAYOUT,{label:(('wrong',),)}):
                with self.assertRaisesRegex(ValueError,'Unexpected'):
                    c.source()

    def test_reject_overlaps(self):
        for where in (*c.AREAS,0x3b4da3,0x3b4e00,0x3b4e46,c.g.f.TABLE+5*0x4da,0x5d60b0,0x5d60e1,
                      0x540000+0x3190//8,0x540000+0x66d0//8):
            changed=bytearray(self.base)
            changed[where]^=1
            with self.subTest(where=hex(where)),self.assertRaises(ValueError):
                c.build(changed)
        with self.assertRaises(ValueError):
            c.build(self.trial)
        changed=bytearray(self.base)
        changed[0x8100:0x8104]=bytes.fromhex('22607a5d')
        with self.assertRaisesRegex(ValueError,'reference'):
            c.guard(changed)
        changed=bytearray(self.base)
        changed[c.g.f.TABLE:c.g.f.TABLE+5]=c.prev.castle.slot_data(c.GUEST-1,c.GUEST)
        with self.assertRaisesRegex(ValueError,'overlap'):
            c.guard(changed)

    def test_buttons(self):
        normal=c.route()
        self.assertEqual(len(normal),c.STOP-c.ENTRY)
        for i in range(3):
            self.assertEqual(normal,c.route(i))
        self.assertEqual([i+c.ENTRY for i,(x,y)in enumerate(zip(normal,c.route(3)))if x!=y],
                         [76504,76505,76506,76508,76509,76510])

    @skipUnless((c.ROOT/'paired/trial-3/field.tsv').exists(),'Requires private guest recordings')
    def test_replays(self):
        self.assertEqual(c.verify(c.ROOT/'paired',self.base,self.trial),
                         {'sha256':c.SHA,'marks':53,'controller':79980,'assisted':4})
