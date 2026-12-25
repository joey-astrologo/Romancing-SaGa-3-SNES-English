import unittest
from tools import coriander_battle_clock as c


class RewardTiming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.parent.read()
        cls.trial=c.apply(cls.base)

    def test_coriander(self):
        self.assertEqual(c.r.sha(self.trial),c.SHA)
        self.assertEqual(c.edits(self.base)[0][1][-4:],bytes.fromhex('2230e261'))
        p=c.guard.START
        self.assertEqual(self.base[p:p+141],self.trial[p:p+141])
        self.assertEqual(self.trial[c.START+31:c.START+35],bytes.fromhex('5c70ded8'))
        self.assertEqual(self.trial[c.START+44:c.START+48],bytes.fromhex('5c30d861'))

    def test_tarragon_rejects_missing_shatter_guard(self):
        with self.assertRaises(ValueError):
            c.edits(c.parent.parent.read())

    def test_refuse_collision(self):
        for pos,value in ((0x20707,0),(0x2ce86,0),(c.START,1),(0x21e230,2),(c.guard.START,0)):
            image=bytearray(self.base)
            image[pos]^=value or 1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                c.edits(image)
        with self.assertRaises(ValueError):
            c.edits(self.base[:2048]+bytes.fromhex('49e261')+self.base[2051:])

    @unittest.skipUnless((c.ROOT/'tarragon/forest/2/95.bin').exists(),'Missing two paired forest studies')
    def test_exits(self):
        self.assertEqual(c.verify(self.trial),2)
        alternate=c.apply(c.guard.guarded(c.parent.parent.read()))
        self.assertEqual(c.r.sha(alternate),'2bf86b4b3d8ba778baa08a5815c5daee7021e8630653b667d834d06abfc7ea2f')
        self.assertEqual(c.verify(alternate,c.ROOT/'tarragon'),2)

    @unittest.skipUnless((c.b.PROOF/'control/cpu61131.bin').exists()and
                         (c.r.CORES/'snes9x_libretro.dylib').exists(),'Missing Thomas state or Snes9x core')
    def test_144_full_states(self):
        self.assertEqual(c.assisted(),144)
