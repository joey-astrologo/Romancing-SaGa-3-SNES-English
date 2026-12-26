import unittest
from unittest.mock import patch

from tools import hibiscus_help as h,hibiscus_help_check as proof


class GovernmentHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.lobelia.read()
        cls.info=h.event(cls.base)
        cls.cart=h.build(cls.base)

    def test_sources(self):
        self.assertEqual(h.callers(),[(0x910,-1,0x951),(0x916,-1,0x952),(0x937,-1,0x953),
                                     (0x939,-1,0x953),(0x93a,-1,0x953)])
        self.assertEqual(list(h.RECORDS.values()),[55516,55530,55547])
        self.assertEqual(max(h.batch.width(line)for pages in h.PAGES.values()for p in pages for line in p),214)
        changed=(h.PAGES[0x953][0],("Higher taxes increase","the nation's wealth!"))
        with patch.dict(h.PAGES,{0x953:changed}):
            with self.assertRaisesRegex(ValueError,'Steam words'):
                h.source(self.base)
        altered=bytearray(self.base)
        altered[0x3c6a78]=0x24
        with self.assertRaisesRegex(ValueError,'Help text'):
            h.source(altered)

    def test_guards_and_layout(self):
        self.assertEqual(h.r.sha(self.cart),h.SHA)
        self.assertEqual(h.BITS,0x6ca632)
        self.assertEqual(len(set(self.info['marks'])),165)
        self.assertEqual(self.info['events'],{0x951:(0x55ea90,0x55ebc9),
                                              0x952:(0x55ebca,0x55ecc5),
                                              0x953:(0x55ecc6,0x55edc4)})
        for k,(a,b)in self.info['events'].items():
            self.assertEqual(h.g.engine.event_direct.SLOT.unpack_from(self.cart,h.g.home.slot(k)),
                             (a&65535,0x55,b&65535))
            old,end=h.NATIVE[k]
            self.assertEqual(self.base[old:end],self.cart[old:end])
            self.assertEqual(self.cart[b-5:b+1],self.base[end-5:end]+bytes(1))
            data=self.cart[a:b]
            self.assertEqual(data.count(b'\x2c'),2)
            self.assertEqual(data.count(b'\x4f\x40'),2)
            self.assertEqual(data.count(b'\x24'),{0x951:2,0x952:3,0x953:3}[k])
        for at in (h.BITS,h.FIRST,0x67a21b,h.g.home.slot(0x953)):
            cart=bytearray(self.base)
            cart[at]^=1
            with patch.object(h,'PARENT',h.r.sha(cart)):
                with self.assertRaisesRegex(ValueError,'Occupied|reader|Different'):
                    h.guard(cart)

    def test_first_row_visible(self):
        correct=proof.pixel(h.ROOT/'trial/main-a/t137270.png')
        proof.ink(correct,h.PAGES[0x951][0])
        correct.paste((0,0,0),(16,143,240,159))
        with self.assertRaisesRegex(ValueError,'ink'):
            proof.ink(correct,h.PAGES[0x951][0])

    def test_replays(self):
        result=proof.joined()
        self.assertEqual((result['assisted'],result['frames'],result['screens']),(22,38760,116))
        self.assertEqual(result['records'],[55516,55530,55547])
