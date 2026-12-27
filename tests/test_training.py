import unittest
from unittest.mock import patch
from tools import meadowsweet as m

t=m.u


class Training(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.trial()

    def test_build(self):
        self.assertEqual(t.r.sha(self.cart),m.SHA)
        before=t.base.read()
        for a,z in ((0x3ca595,0x3ca7ea),(0x532000,0x532800),(0x410000+5*0x805,0x410000+5*0x809)):
            self.assertEqual(self.cart[a:z],before[a:z])

    def test_mesen(self):
        proof=m.tests.verify(self.cart)
        self.assertEqual(proof['foreground'],16000)
        self.assertEqual(len(proof['steam']),8)

    def test_tank_entrances(self):
        samples=m.tank_scene.verify(self.cart)
        self.assertEqual({k:len(v)for k,v in samples.items()},{'Zweig':9,'West Forest':8})

    def test_wording(self):
        with patch.object(t,'GUIDE',t.GUIDE[:-1]):
            with self.assertRaisesRegex(ValueError,'Steam 18839'):
                t.source(self.cart)
        damaged=bytearray(self.cart)
        damaged[0x3ca7cc]^=1
        with self.assertRaisesRegex(ValueError,'Training script'):
            t.source(damaged)

    def test_other_renderers(self):
        for pc in (0x410000+5*0x806,0x3f39e9,0x410000+5*0x809+2):
            damaged=bytearray(self.cart)
            damaged[pc]=0x59 if pc==0x410000+5*0x809+2 else damaged[pc]^1
            with self.assertRaises(ValueError):
                t.pool.check_reader(bytes(damaged))

    def test_inputs(self):
        log=m.tests.log(self.cart,2)
        with self.assertRaisesRegex(ValueError,'Training input'):
            m.tests.dispatch([(n+(k=='choice'),k,v)for n,k,v in log],2)

    def test_missing_letter(self):
        im=m.tests.image(t.folder(self.cart,2)/'page1.png')
        im.paste((0,0,0),(16,15,23,31))
        with self.assertRaisesRegex(ValueError,'Training ink'):
            m.tests.lettering(im,t.GUIDE[0],16,15)
