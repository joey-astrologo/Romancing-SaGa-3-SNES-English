"""Keep the chosen camp lettering and detect changes to army timing."""
import unittest
from tools import holly_monika as m


class Monika(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.CART.read_bytes()
        cls.image=m.build(cls.base)
        cls.root=m.ROOT/'seven'

    def test_masks(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        self.assertEqual(self.image[0x21a940:0x21aa00],m.old.name_window.default_masks('Monika,',m.old.batch.FONT,3))
        self.assertEqual(self.image[0x4284f7:0x42863c],self.base[0x4284f7:0x42863c])
        for pc in (0x420511,0x42063b):
            self.assertEqual(self.image[pc],36)
        with self.assertRaises(ValueError):
            m.build(self.image)

    def test_keyboard_and_memory(self):
        v=m.verify(self.root)
        self.assertEqual(v['joins'],64)
        self.assertEqual(v['army'],19700)
        self.assertEqual(sum(x['screens']for x in v['routes'].values()),238)
        self.assertEqual(sum(len(x['changed'])for x in v['routes'].values()),20)

    def test_bad_timing(self):
        trial=m.build(self.base,delay=0)
        self.assertEqual(trial,(m.ROOT/'first/test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,"Changed army timing"):
            m.army(m.ROOT/'first/army',m.r.sha(trial))
