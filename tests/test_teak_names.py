import json
import unittest
import re
from tools import cumin,teak_names as v


class TeakNames(unittest.TestCase):
    def test_headings(self):
        a=v.u.parent.read()
        b=v.u.build(a)
        digest=v.r.sha(b)
        self.assertEqual(digest,'3e0841f4a98473ec0dedc5bdbcf415cd6a9b3760b8d4546b60503b76b6f3cc55')
        folder=v.ROOT/digest[:8]
        routes=v.v.t.ROOT/'routes'/folder.name
        report=v.verify(folder,routes,b,a)
        self.assertEqual(json.loads((v.ROOT/'verified.json').read_text()),report)
        page=(v.ROOT/'index.html').read_text()
        self.assertEqual(page,v.render(folder,routes,report))
        for href in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((v.ROOT/href).is_file(),href)

    def test_bounds(self):
        for i in range(9):
            for char in v.t.n.CODES:
                name='W'*i+char*(8-i)
                if not name.strip():
                    continue
                pts,gap=v.points(v.t.question(name.rstrip()),256,94)
                self.assertTrue(2<=gap<=5)
                self.assertTrue(all(128<=x<384 and 94<=y<126 for x,y in pts))

    def test_missing_header(self):
        a=v.u.parent.read()
        for i in [0x47d90,0x4c3c5,0x4c2c9,0x529a0,0x6cab00,0x6cb900]:
            with self.assertRaises(ValueError):
                v.u.build(a[:i]+bytes([a[i]^1])+a[i+1:])
