import unittest
from unittest.mock import patch
from tools import snowdrop as a


class StaffRoll(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.u.trial()

    def test_rows_and_cards(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        proof=a.tests.verify(self.cart)
        self.assertEqual((proof['cards'],proof['rows'],proof['white_pixels']),(18,63,37786))
        self.assertEqual(a.u.world_map.routes(self.cart),a.u.world_map.routes(a.r.rom_bytes()))

    def test_staff_selection(self):
        lines=list(a.u.rows(self.cart))
        self.assertEqual([r[2] for r in lines],[*range(53),*range(59,69)])
        self.assertEqual(lines[1][-1],('Tomomi Kobayashi',))
        self.assertEqual(lines[-1][-1],('Akitoshi Kawazu',))
        other=((722,726),*a.u.CREDITS[1:])
        with patch.object(a.u,'CREDITS',other),self.assertRaisesRegex(ValueError,'Original staff name'):
            a.tests.alignment(self.cart)

    def test_bad_tile(self):
        cart=bytearray(self.cart)
        cart[0x790780]^=1
        with self.assertRaisesRegex(ValueError,'Staff patch'):
            a.tests.verify(bytes(cart))

    def test_short_hold(self):
        old,new=[a.r.read_trace(a.u.folder(c))for c in (a.base.read(),self.cart)]
        changed=[(t-int(k=='fade' and v=='12'),k,v)for t,k,v in new]
        with self.assertRaisesRegex(ValueError,'Staff hold'):
            a.tests.timing(old,changed,self.cart)
