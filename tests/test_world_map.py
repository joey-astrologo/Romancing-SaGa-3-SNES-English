import unittest
from tools import edelweiss as e


class Destinations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=e.w.trial()

    def test_east_boundary(self):
        self.assertEqual(e.r.sha(self.cart),e.SHA)
        with self.assertRaisesRegex(ValueError,'terminator'):
            e.w.routes(e.base.read())
        self.assertEqual(e.w.routes(self.cart)[-2:],[(18,0,163,43,24,16,68),(18,1,162,46,160,144,68)])
        p=e.w.END
        self.assertEqual(self.cart[p+1:p+1121],e.base.read()[p:p+1120])
        self.assertEqual(self.cart[p+1121:p+1137],e.base.read()[p+1121:p+1137])

    def test_ordinary_and_assisted(self):
        proof=e.tests.verify(self.cart)
        self.assertEqual((proof['destinations'],proof['locations'],proof['setup_screens']),(52,64,22))

    def test_map_data_guards(self):
        for pc in (0x26e2ed,0x790400,0x790300,0x790700):
            image=bytearray(self.cart)
            image[pc]^=1
            with self.assertRaisesRegex(ValueError,'Map patch'):
                e.tests.verify(bytes(image))

    def test_cursor_regression(self):
        before=e.m.folder(e.base.read(),'travel')
        early=e.w.ROOT/'7725045d/travel-checked'
        with self.assertRaisesRegex(ValueError,'Cursor'):
            e.tests.travel((before,early))
