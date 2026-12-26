import json
import re
import struct
import unittest
from tools import oleander_check as c, primrose

q,o=c.q,c.o


class SquareCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=primrose.read()
        cls.image=q.apply(cls.base)

    def test_identity_and_bounds(self):
        self.assertEqual(q.r.sha(self.image),'04bb364190dc8378f32ca6e8a099efcb60dc36c8608931b7a93d1f577b26d963')
        base=c.run.parent()
        self.assertEqual(q.r.sha(base),o.PARENT)
        self.assertEqual(q.r.sha(q.apply(base)),'f8ca1231d96547e7cae8aaa680001d65dfa348c3d2956d9e52f94dd315c168a0')
        edits=q.edits(self.base)
        self.assertTrue(all(k+len(v)<=end for (k,v),(end,_) in zip(edits,edits[1:])))
        self.assertEqual(self.base[0x3d0000:0x3e0000],self.image[0x3d0000:0x3e0000])
        self.assertEqual(self.image[0x2380f:0x23813],q.h('2200c268'))
        self.assertEqual(self.image[0x68c277:0x68c27b],q.h('5c008668'))

    def test_palace_indices_and_aliases(self):
        words=struct.Struct('<256H')
        self.assertEqual(words.unpack_from(self.base,0x687000),words.unpack_from(self.image,0x688000))
        self.assertEqual(self.image[0x688624:0x688628],q.h('bf008068'))
        before,after=[words.unpack_from(b,0x686b00)for b in (self.base,self.image)]
        changes={key for key in range(256)if before[key]!=after[key]}
        self.assertEqual(changes,{0,8,0x9e,0x94})
        for k in changes:
            self.assertEqual(before[k],0)
            self.assertNotEqual(self.image[0x687500+after[k]],k)
        self.assertEqual(self.image[0x6871fd:0x687200],q.h('4c0071'))
        self.assertEqual(0x68721b+struct.unpack_from('b',self.image,0x68721a)[0],0x6871fd)

    def test_every_record_and_strip(self):
        for i,(src,actor,origin,width,title,slot,size,m,mask)in enumerate(o.ROWS.values()):
            idx=self.image[0x687000+src%256]
            self.assertEqual(idx,1+18*i)
            for pc,wait in [(0x688300,o.WAITS[i]),(0x686f00,q.WAITS[i])]:
                self.assertEqual(o.q.j.p.ROW.unpack_from(self.image,pc+idx),
                                 (src,actor,origin,width,m-1,0x8a30+2*(origin-0x404),mask,size,wait))
            pixels=self.image[0x680000+mask:0x680000+mask+2*m]
            self.assertEqual(pixels,o.q.j.p.f.mask(title,width,m))
            ink,edge=c.c.points(title)
            self.assertLess(max(x for x,y in ink|edge),(m-16)//2)

    def test_modified_data_rejected(self):
        for location,chunk in [(0x23810,None),(0x68c200,None),(0x288000,None),(0x686f12,None),
                               (0x687110,None),(0x686b00,None),(0x68721a,None),(0x3d2b94,None),
                               (0x4321,q.h('bf208168')),(0x410000,q.h('5d95680500'))]:
            bad=bytearray(self.base)
            if chunk:
                bad[location:location+len(chunk)]=chunk
            else:
                bad[location]^=1
            with self.subTest(at=hex(location)),self.assertRaises(ValueError):
                q.edits(bad)

    @unittest.skipUnless((c.ROOT/'checks.json').exists(),'Requires local paired captures')
    def test_fresh_and_legacy_recordings(self):
        checks=c.full()
        self.assertEqual(checks,json.loads((c.ROOT/'checks.json').read_text()))
        self.assertEqual(len(checks['clocks']),87)
        self.assertEqual(checks['controls'],dict(palace_pairs=10,workshop=12,panels=97))
        self.assertEqual(sum(x['visible']for x in checks['groups'].values()),902)
        self.assertEqual(sum(x['frames']for x in checks['groups'].values()),8005)
        page=c.gallery(checks,c.ROOT)
        self.assertEqual((c.ROOT/'index.html').read_text(),page)
        for path in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((c.ROOT/path).exists(),path)
