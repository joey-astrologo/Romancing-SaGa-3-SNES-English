import json
import re
import unittest
from tools import chive_check as study

m=study.m


class WideBow(unittest.TestCase):
    def test_image(self):
        base=m.image()
        with self.assertRaisesRegex(ValueError,'Wrong bow parent'):
            m.build(m.c.image())
        cart=m.build(base)
        self.assertEqual(m.r.sha(cart),m.SHA)
        self.assertEqual(cart[m.fifth.HOOK+1],5)
        for start,end in [(0x19e503,0x19e540),(0x2a0f50,0x2a0f80),(0x3d0000,0x3e0000),
                          (0x5d4000,0x5d4020),(0x6a9a00,0x6aa000)]:
            self.assertEqual(cart[start:end],base[start:end])
        for key,delay in m.DELAYS.items():
            address,ptr,row,cells,_=m.c.ROWS[key]
            pos=0x6a0000+address
            _,_,title,dest,size=m.c.LABELS[ptr]
            self.assertEqual((title,cells),(study.ROWS[row],7))
            self.assertEqual(m.c.struct.unpack_from('<8H',cart,pos),
                             (10,7,0x404+512*row,row,size-1,0x8a30+1024*row,dest,delay))
            self.assertEqual(cart[0x6a0000+dest:0x6a0000+dest+2*size],m.c.q.strips(title,size))

    def test_replays_and_report(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.root/'results.json').read_text()))
        self.assertEqual(len(data['mesen']['draws']),32)
        self.assertEqual(len(data['mesen']['widths']),6)
        self.assertTrue(all(x==y for x,y in data['mesen']['widths'].values()))
        self.assertEqual({k:v[-1] for k,v in data['mesen']['draws'].items()if any(v)},
                         {'widevolley':58,'lastid':-304,'wrong':44})
        routes=data['routes']
        self.assertEqual([routes[h]['changed_ram'] for h in study.play.HEROES],[580,0,0])
        self.assertEqual(sum(x['frames']for x in data['panels']),580)
        self.assertEqual({(routes[k]['command'],routes[k]['restored'])for k in study.play.BACK},
                         {(c,t)for c in ('Defend','Flee')for t in study.ROWS.values()})
        page=study.gallery(data)
        self.assertEqual(page,(study.root/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',page)
            else:
                self.assertTrue((study.root/url).is_file(),url)
        data['panels'].pop()
        with self.assertRaisesRegex(ValueError,'Missing wide bow evidence'):
            study.gallery(data)
