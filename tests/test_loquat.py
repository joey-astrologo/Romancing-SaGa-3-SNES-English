import unittest
from tools import field_branches as branches, loquat_trial as u, loquat_review as trial


class Loquat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=u.base.read()
        cls.cart=u.build(cls.parent)

    def test_routes(self):
        for cart in (self.parent,self.cart):
            data=branches.verify(cart)
            self.assertEqual(len(data['inline']),6)
            self.assertEqual(data['role_paths'],28)
            self.assertEqual(data['initials'],27)
            self.assertEqual(len(data['helper_callers']),8)
        self.assertEqual(data['scan'],dict(selected=1273,candidates=70148,marked=68183))

    def test_skip_guard(self):
        data=bytes.fromhex('33a9444e020b8b50')
        commands={0:False,3:False,5:False,7:True}
        self.assertEqual(branches.trace(data,commands,0,8,4),{0,3,7})
        with self.assertRaisesRegex(ValueError,'helper call'):
            branches.trace(data,commands,0,8,1)
        with self.assertRaisesRegex(ValueError,'Invalid branch'):
            branches.trace(data[:4]+b'\1'+data[5:],commands,0,8,4)

    def test_combined(self):
        self.assertEqual(u.r.sha(self.cart),trial.SHA)
        self.assertEqual(len({x for row in u.LINES.values() for x in row}),16)
        _,pairs,data,_=trial.review(self.parent,self.cart)
        self.assertEqual(len(pairs),18)
        self.assertEqual(data['items']['fast'],dict(pairs=8,ticks=21844,panels=24,marks=62))
        event=data['tournament']
        self.assertEqual((event['records'],event['screens'],event['pixels']),(11,14,16202))
        self.assertNotEqual(event['draws'][0][0],event['draws'][1][0])

    def test_hold_only(self):
        fast=u.build(self.parent,32)
        self.assertEqual(u.r.sha(fast),trial.FAST)
        diff=bytearray(fast)
        for base in u.checkpoint.HEADERS:
            diff[base+28:base+32]=self.cart[base+28:base+32]
        a,z=u.field_inventory.spans(fast)[0x572]
        self.assertEqual((a,z),(0x46d620,0x46d7f0))
        self.assertEqual((fast[a+132],self.cart[a+132]),(32,80))
        diff[a+132]=80
        self.assertEqual(bytes(diff)==self.cart,True)
