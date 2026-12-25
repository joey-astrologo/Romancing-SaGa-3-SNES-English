import json
import re
import unittest
from tools import pepper_walk_check as proof

walk=proof.walk


class JulianPub(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(walk.r.sha(walk.road()),'dbd6e24b302dcac324d2ed01d50e802776147e273ca561054341d5d19b7112f7')
        self.assertEqual(walk.r.sha(walk.castle()),'6dc6b4ec5d7568c65a930a03dd714fdb48de3fe8bbe33808a28ee0abf7688b45')
        for hero,tick in [('sarah',136340),('ellen',137262)]:
            left,right=[walk.tape(hero,trial)for trial in (False,True)]
            self.assertEqual(len(left),len(right))
            self.assertEqual([i for i,(x,y)in enumerate(zip(left,right))if x!=y],list(range(tick,tick+3)))
            self.assertEqual(right[tick:tick+3],bytes([8])*3)
            self.assertEqual(right[134550:134553],bytes([5])*3)
            self.assertEqual(right[134850:134853],bytes([5])*3)

    def test_outcomes(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.root/'results.json').read_text()))
        for name,actor,windows,end in [('sarah',2,6,136662),('ellen',1,17,137584)]:
            self.assertEqual((data[name]['recruit'],data[name]['windows'],data[name]['returned']),(actor,windows,end))
        page=proof.gallery(data)
        self.assertEqual(page,(proof.root/'index.html').read_text())
        for link in re.findall(r'(?:href|src)="([^"]+)"',page):
            if not link.startswith('#'):
                self.assertTrue((proof.root/link).is_file(),link)

    def test_recruitment_order(self):
        from tools import pepper_orders as orders
        data=json.loads((orders.ROOT/'results.json').read_text())
        self.assertEqual(data['sha256'],proof.SHA)
        for hero,actor,reply in [('thomas',3,'490'),('khalid',4,'492')]:
            row=orders.verify(hero)
            self.assertEqual(row,data[hero])
            self.assertEqual((row['actor'],row['reply']),(actor,reply))
        page=orders.gallery(data)
        self.assertEqual(page,(orders.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((orders.ROOT/url).is_file())
