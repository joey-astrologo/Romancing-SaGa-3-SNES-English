import unittest
from tools import lupine_check as q


class Yarmouth(unittest.TestCase):
    def test_all_visits(self):
        q.supplement()
        self.assertEqual(q.verify(),dict(pairs=13,frames=38900,panels=17,marks=295))
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())

    def test_sources(self):
        m=q.m
        cart=m.parent.read()
        self.assertEqual(m.r.sha(m.build(cart)),q.SHA)
        for pc in [0x384ea0,0x3baf74,0x3bafeb,0x3bae6d]:
            broken=bytearray(cart)
            broken[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                m.source(broken)
        for i,pages in m.PAGES.items():
            size=13 if i in m.WIDE else 8
            for page in pages:
                self.assertLessEqual(len(page),4 if size==13 else 3)
                for line in page:
                    self.assertLessEqual(m.f.batch.width(line),size*16)

    def test_taps(self):
        for key in q.u.KEYS:
            a,b=[q.u.inputs(key,v)[1]for v in (False,True)]
            self.assertEqual(len(a),len(b))
            diff=[i for i,v in enumerate(zip(a,b))if v[0]!=v[1]]
            self.assertEqual(diff,[t+i for t in [30134,30334]for i in range(3)]if key=='rumor'else[])
            self.assertTrue(all(a[i]==255 and b[i]==8 for i in diff))

    def test_deferred_scenes(self):
        b=q.r.rom_bytes()
        for n in (0x634,0x635):
            code=n.to_bytes(2,'big')
            self.assertNotIn(code,b[0x380d00:0x390000])
            hits=[k for k,_,a,z in q.m.f.sfc.event_ranges(b)if code in b[a:z]]
            self.assertEqual(hits,[0x554]if n==0x635 else [])
            self.assertNotIn(n,q.m.LINES)
        # 06 is the final operand of 36 B7 06, 35 starts another command.
        self.assertEqual(b[0x3b77a4:0x3b77aa],bytes.fromhex('36b70635b581'))
