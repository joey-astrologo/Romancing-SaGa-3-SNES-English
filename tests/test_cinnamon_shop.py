from unittest import TestCase

from tools import cinnamon_shop as t


class CinnamonShop(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=t.menus.source()
        cls.image=t.apply(cls.control)

    def test_layout(self):
        self.assertEqual(t.r.sha(self.image),t.SHA)
        self.assertEqual(t.layout(self.control),dict(armor_cells=6,detail_end=0x30e,
                                                     first_digit=0x310,quote=0x320))
        self.assertEqual([(p,len(x))for p,x in t.edits(self.control)],
                         [(0x56bc3,6),(0x56d97,5),(0x56ee4,6),(0x5ae000,1358)])
        self.assertEqual(t.references(self.control),t.references(t.r.rom_bytes()*2))
        combined=t.apply(t.menus.apply(self.control))
        self.assertTrue(t.menus.forms.corrected(combined))
        self.assertEqual(combined[0x5ae000:0x5af000],self.image[0x5ae000:0x5af000])

    def test_guards(self):
        for p in (0x5ae020,0x56ee4,0x3e0180,0x5c4300,0x52e7f):
            bad=bytearray(self.control)
            bad[p]^=1
            with self.subTest(p=p),self.assertRaises(ValueError):
                t.apply(bytes(bad))
        bad=bytearray(self.control)
        bad[0x400:0x404]=bytes.fromhex('2200e05a')
        with self.assertRaises(ValueError):
            t.edits(bytes(bad))

    def test_values(self):
        self.assertEqual(t.fields(self.control,9),((0,128,14),))
        self.assertEqual(t.fields(self.control,80),((0,112,10),(1,112,40)))
        self.assertEqual(t.fields(self.control,87),((1,112,0),))
        self.assertEqual(t.fields(self.control,95),((1,112,99),))
        self.assertEqual(t.fields(self.control,106),((0,128,37),(1,128,15)))
        self.assertEqual(t.fields(self.control,0),())
        self.assertEqual(len({bytes(t.glyphs(self.control,i))for i in range(100)}),100)

    def test_replays(self):
        results=t.verify(t.ROOT/'recheck',self.control,self.image)
        self.assertEqual([sum(row[k]for row in results.values())for k in
                          ('states','scenes','fields','uploads')],[10983,93,60,37])
        self.assertEqual(max(row['extra_clocks']for row in results.values()),2856)
