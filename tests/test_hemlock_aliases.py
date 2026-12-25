"""Cold-boot alias displays, fallbacks and optional compact figures."""
from unittest import TestCase
from tools import hemlock_aliases as t, hemlock_alias_digits as d


class DessertNames(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.CART.read_bytes()
        cls.image=t.apply(cls.base)
        cls.compact=d.apply(cls.image)

    def test_masks(self):
        self.assertEqual(tuple(t.NAMES),('Sherbert','Mille Feuille','Candy','Crepe',
                                         'Souffle','Bavarois','Eclair','Tarte'))
        widths=[]
        for i,label in enumerate(t.NAMES):
            points,width=t.shop_prompts.latin.compose(label,t.shop_prompts.batch.FONT)
            start=0x5d9200+512*i
            packet=self.image[start:start+512]
            self.assertEqual(t.ink(packet),{(x-1,y*2+j) for x,y in points for j in range(2)})
            self.assertEqual(packet[256:],bytes(256))
            widths.append(width)
        self.assertEqual(widths,[47,63,33,32,39,47,31,31])

    def test_bounds(self):
        self.assertEqual(t.r.sha(self.image),t.SHA)
        self.assertEqual(t.r.sha(self.compact),d.SHA)
        self.assertEqual(self.base[0x3d1580:0x3d15d0],self.compact[0x3d1580:0x3d15d0])
        self.assertEqual(self.base[0x5d8000:0x5d9000],self.compact[0x5d8000:0x5d9000])
        with self.assertRaises(ValueError):
            t.apply(self.compact)
        with self.assertRaises(ValueError):
            d.apply(self.base)

    def test_saves_and_menus(self):
        checks=[t.verify(t.ROOT/'matrix',self.base,self.image),d.verify(d.ROOT,self.image,self.compact)]
        for result in checks:
            self.assertEqual(set(result),set(t.MODES))
            self.assertEqual(sum(x['states'] for x in result.values()),26810)
            self.assertEqual(sum(x['brightness'] for x in result.values()),49520)
            self.assertEqual(sum(x['frames'] for x in result.values()),460)
            self.assertEqual(sum(len(x['images']) for x in result.values()),100)
        self.assertEqual([checks[0][key]['id'] for key in ('low','high')],[32,41])
        self.assertEqual(checks[0]['roll4']['name'],'Souffle')
