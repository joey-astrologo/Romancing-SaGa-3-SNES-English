from unittest import TestCase
from unittest.mock import patch
from tools import thyme as t, thyme_names as n

k=t.k


class KitchenCase(TestCase):
    def test_source_and_pauses(self):
        base=t.b.read()
        event=k.event(base)
        self.assertEqual(event['events'],{0x84b:(k.START,0x5386ed)})
        self.assertEqual(len(set(event['marks'])),136)
        self.assertEqual(len(event['pauses']),9)
        self.assertEqual(len(k.JP),7)
        image=k.build(base)
        self.assertEqual(image[k.LO:k.HI],base[k.LO:k.HI])
        self.assertEqual({k.START+i*8+bit for i,mask in enumerate(image[k.MASK:k.MASK+(k.END-k.START)//8])
                          for bit in range(8) if mask&(1<<bit)},set(event['marks']))
        self.assertTrue(all(k.START<=v<0x5386ed for v in event['marks']))
        for address in [k.SLOT,k.START,k.LO,k.MASK,0x5d6000,0x5d64ff,0x5d3068]:
            bad=bytearray(base)
            bad[address]^=1
            with self.subTest(offset=hex(address)),self.assertRaises(ValueError):
                k.build(bytes(bad))

    def test_steam_wording_and_page_boundaries(self):
        for pages in [(('Something else',),), (('Drilled?', "Surely there's a nicer", 'word you can use.'),)]:
            with patch.dict(k.PAGES,{59993:pages}),self.assertRaisesRegex(ValueError,'Kitchen text differs'):
                k.source()

    def test_controller_only_changes_in_the_kitchen(self):
        for sarah,offset in [(True,420),(False,0)]:
            old,new=(n.keys(sarah,english)for english in (False,True))
            self.assertEqual(len(new),len(old))
            self.assertEqual([i+offset for i,(a,b)in enumerate(zip(old,new))if a!=b],
                [i+j for i in (6929,6939,6959,7035,7049,7060,7079,7085,7139)for j in range(4)])
            for frame in k.EN:
                start=frame-offset
                self.assertEqual(new[start:start+4],bytes([k.road.core.A])*4)

    def test_name_pixels(self):
        self.assertEqual(n.verify(t.ALIGNED),dict.fromkeys(('Luna','Sarah',*n.EDITS),41))
        with self.assertRaisesRegex(ValueError,'Kitchen lettering'):
            n.ink(t.ALIGNED/'route','Thomas')
