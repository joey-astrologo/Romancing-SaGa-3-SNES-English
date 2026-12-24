"""Keep both Steam branches, the return delimiter and the untouched army route."""
import unittest
from unittest.mock import patch

from tools import yew_rumors as e


class Forest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=e.ROM.read_bytes()
        cls.cart,cls.slots,cls.marks=e.compile_events(cls.base)
        cls.root=e.ROOT/'paired'

    def test_opengs0_and_actor_flags(self):
        self.assertEqual(e.source(),e.r.rom_bytes())
        self.assertEqual(self.cart[0x535000:0x535005],bytes.fromhex('33a9330851'))
        self.assertEqual(self.cart[0x535400:0x535404],bytes.fromhex('33a9334e'))
        self.assertEqual(self.cart[0x535471:0x535494],b'\x46\x46'+self.base[0x3c24e8:0x3c2509])
        self.assertTrue(all(e.a.batch.width(s)<=128 for p in e.PAGES for s in p))
        with patch.object(e,'PAGES',(('Changed',),*e.PAGES[1:])):
            with self.assertRaisesRegex(ValueError,'wording'):
                e.source()

    def test_only_two_slots(self):
        from tools.juniper_merge import overlay
        self.assertEqual(self.slots,{0x84f:(0x535000,0x535150),0x850:(0x535400,0x535494)})
        slot=e.a.directory_trial.TABLE+5*0x84f
        overlay(bytearray(self.base),self.base,self.cart,
                [(slot,slot+10),(0x535000,0x535151),(0x535400,0x535495),(0x540a00,0x540b00)])
        self.assertEqual(e.r.sha(self.cart),e.SHA)
        self.assertEqual(self.cart,(self.root/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Expected Yew'):
            e.build(self.cart)

    def test_terminators_and_markers(self):
        for key,(start,end) in self.slots.items():
            off=e.a.directory_trial.TABLE+5*key
            self.assertEqual(e.a.event_direct.SLOT.unpack_from(self.cart,off),(start&65535,83,end&65535))
            self.assertEqual(self.cart[end],0x24)
        self.assertEqual(len(self.marks),89)
        self.assertEqual({0x535000+8*i+j for i,v in enumerate(self.cart[0x540a00:0x540b00])
                          for j in range(8)if v&(1<<j)},self.marks)

    def test_five_routes(self):
        for hero,n in zip(e.HEROES,(38,80,80,80,32)):
            with self.subTest(hero=hero):
                result=e.pair(self.root,hero)
                self.assertEqual(result['states'],n)
                self.assertEqual(len(result['pages']),{'julian':3,'khalid':0}.get(hero,4))

    def test_no_stale_pages(self):
        with patch.object(e,'PAGES',(('Missing',),*e.PAGES[1:])):
            with self.assertRaisesRegex(ValueError,'foreground'):
                e.screens(self.root/'julian/before',self.root/'julian/after','julian')
        with self.assertRaisesRegex(ValueError,'Wrong forest image'):
            e.read(self.root/'ellen/after','ellen',e.yew.SHA,True)

    def test_campaign(self):
        self.assertEqual(e.campaign(self.root/'army'),dict(relocated=52,battle_frames=18347,panels=16))
