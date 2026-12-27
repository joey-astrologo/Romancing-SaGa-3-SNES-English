import unittest
from tools import hollyhock as a


class Tournament(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.bracket.trial()

    def test_sources(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        names=a.bracket.labels(self.cart)
        self.assertEqual([(i,en)for i,(ja,en)in enumerate(names)if ja=='ゴブリンズ'],
                         [(0,'The Goblins'),(10,'By the Gobs')])
        self.assertEqual(names[15][1],'Team SaGa')

    def test_registration_and_panels(self):
        proof=a.tests.verify(self.cart)
        self.assertEqual((proof['teams'],proof['labels'],proof['formation_draws']),(16,212,4))

    def test_pointer_and_formation_guards(self):
        for pc in (0x5998c0,0x5a7496,0x5acd40):
            cart=bytearray(self.cart)
            cart[pc]^=1
            with self.assertRaisesRegex(ValueError,'Tournament patch'):
                a.tests.verify(bytes(cart))

    def test_draw_guard(self):
        log=a.tests.trace(self.cart,a.bracket.folder(self.cart,'draw'))
        # Corrupt the second ID on both sides to exercise the known draw check.
        bad=[(n,k,s[:2]+'00'+s[4:] if k=='draw' else s) for n,k,s in log]
        with self.assertRaisesRegex(ValueError,'Roster'):
            a.tests.compare(bad,bad,'draw')
