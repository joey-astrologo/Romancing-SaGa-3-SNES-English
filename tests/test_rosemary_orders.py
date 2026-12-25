import unittest
from tools import parsley as p, rosemary_orders as o


class Orders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.read()
        cls.first=o.f.apply(o.m.apply(cls.base))
        cls.guarded=o.f.guard(cls.first)
        cls.image=o.apply(cls.guarded)

    def test_rebuild(self):
        self.assertEqual(o.r.sha(self.image),'bc7adba829f8617a9c0291c36709f062e8cd550dabce62ed29f58ef703c6ebba')
        self.assertEqual(self.image[o.m.SOURCE:o.m.SOURCE+588],self.base[o.m.SOURCE:o.m.SOURCE+588])
        for bad in [self.first,self.image]:
            with self.assertRaises(ValueError):
                o.apply(bad)

    def test_corruption(self):
        for pc in (o.TABLE,o.ART,o.END-1,o.m.SOURCE+12*48,o.m.CODE+9,o.f.HIT):
            damaged=bytearray(self.guarded)
            damaged[pc]^=1
            with self.assertRaises(ValueError):
                o.apply(bytes(damaged))

    def test_all_menu_targets(self):
        from struct import unpack
        menu=o.labels(self.base)
        self.assertEqual(set(menu),set(range(1,45))|{48})
        self.assertEqual(menu[24][3],'Trebuchet Unit')
        self.assertEqual(menu[1][3],menu[29][3])
        cells=unpack('<1024H',self.image[o.TABLE:o.TABLE+2048])
        self.assertEqual(len(set(cells)),271)
        self.assertEqual(cells.count(0),1024-270)
        for slot,_,_,name,raw in menu.values():
            data=bytes.fromhex(raw)
            pos=0
            points=set()
            for j in range(6):
                pos+=1+(data[pos]<0x24)
                pc=0x680000+cells[0xc0+12*slot+pos]
                self.assertTrue(o.m.MASKS<=pc<o.m.END or o.ART<=pc<o.END)
                for y in range(14):
                    for x in range(16):
                        if self.image[pc+8*(x//8)+128*(y//8)+y%8]&(128>>(x%8)):
                            points.add((16*j+x,y+1))
            self.assertEqual(points,o.lettering(name))

    def test_campaign_and_assisted_menus(self):
        results=o.verify(o.ROOT,self.base,self.guarded,self.image)
        self.assertEqual((results['slots'],results['natural'],results['assisted']),(45,6,39))
