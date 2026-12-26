"""Coverage of the bank-73 reader, bitmap splits and old-bank timing."""
import unittest
from tools import larkspur_pool_check as ck

s,b=ck.p,ck.b


class FieldPool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.read()
        cls.image=s.build(cls.base)
        cls.free=s.free(cls.base)

    def test_source(self):
        self.assertEqual(s.r.sha(self.image),'378c1769021f0b72e5cfe387c1d5d01f612bf06c59c2aa6d07e19d0400f901d1')
        self.assertEqual((len(self.free),sum(z-a for a,z in self.free)),(84,62080))
        self.assertIn((0x734068,0x734c40),self.free)
        self.assertIn((0x737f48,0x738bd0),self.free)
        self.assertEqual(self.image[s.FIRST:s.STOP],self.base[s.FIRST:s.STOP])
        self.assertEqual(self.image[s.BRANCH],0x3c)
        self.assertEqual(self.base[s.BRANCH],0x2a)
        self.assertEqual(self.image[s.c.HOOK:s.c.HOOK+256],self.base[s.c.HOOK:s.c.HOOK+256])
        self.assertEqual(self.image[0x410000:0x410000+5*3072],self.base[0x410000:0x410000+5*3072])
        s.validate(self.image,[])
        with self.assertRaises(ValueError):
            s.build(self.image)

    def test_reader_guards(self):
        for pos in (s.BRANCH,s.CODE,s.CODE+69,s.c.CODE+4,s.c.HOOK+0x9b,0x415841,*s.TABLES):
            damaged=bytearray(self.image)
            damaged[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                s.validate(bytes(damaged),[])
        damaged=bytearray(self.image)
        damaged[s.f.slot(0x4ab)+2]=0x77
        with self.assertRaises(ValueError):
            s.check_reader(bytes(damaged))

    def test_fence(self):
        for points in ((0x720000,),(0x740000,),(0x734050,),(0x738000,)*2):
            with self.subTest(points=points),self.assertRaises(ValueError):
                s.edits(self.base,points)
        with self.assertRaises(ValueError):
            s.map_edits(self.image,0x737fff,0x738000,[0x737fff])
        with self.assertRaises(ValueError):
            s.map_edits(self.image,0x737ff8,0x738000,[0x738000])
        with self.assertRaises(ValueError):
            s.map_edits(self.image,0x734040,0x734050,[])

    def test_quarters(self):
        marks=(0x737fff,0x738000,0x738007)
        edits=s.map_edits(self.image,0x737ff8,0x738008,marks)
        self.assertEqual(edits,[(0x7244df,b'\x80'),(0x72cad0,b'\x81\x00')])
        joined=s.c.q.yew.join(self.image,self.image,edits)
        s.validate(joined,marks)
        with self.assertRaises(ValueError):
            s.map_edits(joined,0x737ff8,0x738008,marks)
        for start in s.STARTS.values():
            cart,points=s.relocate(self.base,start)
            payload=dict(s.help_data()['edits'])[s.c.q.p.h.FIRST]
            self.assertEqual(payload,cart[start:start+len(payload)])
            for a,raw in s.map_edits(self.image,start,start+len(payload)-1,points):
                self.assertEqual(cart[a:a+len(raw)],raw)
            with self.assertRaises(ValueError):
                s.map_edits(cart,start,start+len(payload)-1,points)

    def test_controls(self):
        rows=ck.verify()
        self.assertEqual(rows.pop('before'),dict(selectors=3072))
        self.assertEqual(set(rows),{'empty','full','low','middle','high'})
        for key,data in rows.items():
            hits={'empty':0,'full':65536}.get(key,165)
            expected=dict(selectors=3072,probes=147912,hits=hits,legacy=6002)
            if key!='full':
                expected.update(routes=14,frames=27720,screens=84)
            self.assertEqual(data,expected)
        self.assertEqual((ck.ROOT/'index.html').read_text(),ck.gallery())
