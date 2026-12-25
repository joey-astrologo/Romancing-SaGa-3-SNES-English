from collections import Counter
import json
import re
import unittest
from tools import mint_check as study

m,p=study.m,study.p


class FiveCellBow(unittest.TestCase):
    def test_cartridge(self):
        base=m.image()
        with self.assertRaisesRegex(ValueError,'Unexpected bow menu'):
            m.build(m.m.image())
        cart=m.build(base)
        self.assertEqual(m.r.sha(cart),m.SHA)
        for start,end in ((0x3d0000,0x3e0000),(0x5d4000,0x5d4020),(0x6aa400,0x6aa460),
                          (0x6a9044,0x6a9140),(0x6a97e0,0x6a9800)):
            self.assertEqual(cart[start:end],base[start:end])
        self.assertEqual(cart[0x5e69a7],5)
        for key,count in m.DELAYS.items():
            slot,ptr,row,width,_=m.c.ROWS[key]
            _,_,title,src,n=m.c.LABELS[ptr]
            self.assertEqual((title,width),(p.R if 'volley'in key else p.W,5))
            self.assertEqual(m.c.struct.unpack_from('<8H',cart,0x6a0000+slot),
                             (10,width,0x404+row*512,row,n-1,0x8a30+1024*row,src,count))
            self.assertEqual(cart[0x6a0000+src:0x6a0000+src+2*n],m.c.q.strips(title,n))
        for dest,src in [(0x9780,0x97c0),(0x9790,0x97d0),(0x9990,0x98b0)]:
            self.assertEqual(cart[0x6a0000+dest:0x6a000e+dest],cart[0x6a0000+src:0x6a000e+src])
        code=m.split_copy(base)
        self.assertEqual(cart[0x6aa644:0x6aa644+len(code)],code)
        for off in (8,19,27,35,46):
            self.assertEqual((code[off],off+2+code[off+1]),(0xd0,0x32))

    def test_replays(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.root/'results.json').read_text()))
        routes=data['routes']
        self.assertEqual(sum(routes[h]['frames']for h in p.HEROES),541143)
        self.assertEqual(sum(routes[h]['screens']for h in p.HEROES),65)
        self.assertEqual(Counter(routes[k]['command'] for k in p.BACK),{'Defend':6,'Flee':4})
        for cmd in ('Defend','Flee'):
            self.assertEqual({(p.BACK[k][2],routes[k]['restored'])for k in p.BACK
                              if routes[k]['command']==cmd},{(n,t)for n in (1,2)for t in (p.W,p.R)})
        panels=data['visits']
        self.assertEqual(Counter(tuple(x['order'])for group in panels.values()for x in group),
                         {(p.R,):7,(p.R,p.W):42,(p.W,p.R):63})
        for hero,count in [('ellen',1951),('sarah',1445)]:
            self.assertEqual(routes[hero]['changed_ram'],count)
            self.assertEqual(sum(x['frames']for x in panels[hero]),count)
        draws=data['mesen']['draws']
        self.assertEqual(len(draws),47)
        self.assertEqual(sum(any(v) for v in draws.values()),19)
        self.assertEqual(len(data['mesen']['widths']),6)
        self.assertTrue(all(a==b for a,b in data['mesen']['widths'].values()))
        html=study.gallery(data)
        self.assertEqual(html,(study.root/'index.html').read_text())
        self.assertEqual(html.count('<img '),256)
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',html)
            else:
                self.assertTrue((study.root/url).is_file(),url)
        panels['ellen'].pop()
        with self.assertRaisesRegex(ValueError,'Missing menu comparisons'):
            study.gallery(data)
