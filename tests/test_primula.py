import json
import re
import unittest
from tools import primula_check as c

u=c.u


class Primula(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=u.j.read()

    def test_regions_and_bounds(self):
        spans=u.free(self.base)
        self.assertEqual(sum(b-a for a,b in spans),55416)
        self.assertTrue(all(a%8==b%8==0 and u.FIRST<=a<b<=u.STOP for a,b in spans))
        lo,hi=spans[0][0],spans[-1][1]
        want=bytearray(u.SIZE)
        want[(lo-u.FIRST)//8]=1
        want[(hi-u.FIRST)//8-1]=128
        self.assertEqual(dict(u.edits(self.base,[lo,hi-1]))[u.TABLE],want)
        for marks in ([u.FIRST-1],[u.FIRST],[u.STOP-1],[u.STOP],[spans[0][1]],[lo]*2):
            with self.assertRaises(ValueError):
                u.edits(self.base,marks)

    def test_parent_and_entry(self):
        changed=bytearray(self.base)
        changed[u.HOOK+0x56]^=1
        with self.assertRaisesRegex(ValueError,'dispatcher'):
            u.reader(changed)
        with self.assertRaisesRegex(ValueError,'Jonquil'):
            u.build(changed)
        empty=u.build(self.base)
        self.assertEqual(empty[u.HOOK+0xa0:u.HOOK+0xc7],self.base[u.HOOK+0xa0:u.HOOK+0xc7])
        self.assertEqual(empty[u.HOOK+0xf8:u.HOOK+0x108],self.base[u.HOOK+0xf8:u.HOOK+0x108])
        self.assertEqual(empty[u.q.TABLE:u.q.TABLE+u.q.SIZE],self.base[u.q.TABLE:u.q.TABLE+u.q.SIZE])

    def test_sweeps_and_pixels(self):
        result=c.verify()
        self.assertEqual(result,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual(result['help'],dict(routes=14,frames=27720,screens=84))
        self.assertEqual([result['sweeps'][k]['hits']for k in ('empty','example','full')],[0,165,61440])
        html=c.render()
        self.assertEqual((c.ROOT/'index.html').read_text(),html)
        self.assertEqual(html.count('<img'),28)
        for link in re.findall(r'(?:href|src)="([^"]+)"',html):
            self.assertTrue((c.ROOT/link).is_file(),link)

    def test_dynamic_branch(self):
        from tools import primula_probe as a, primula_names as name, azalea_routes as routes
        base=a.s.parent()
        info=a.s.event(base)
        plain=a.s.plain(base)
        pc=info['name']
        end=info['events'][0x47c][1]
        demo=name.install(plain,pc,end)
        proof=a.verify(a.ROOT/u.r.sha(demo)[:8],demo,info)
        self.assertEqual(proof,dict(branches=276,bank=74184))
        for pointer,limit in ((pc+1,end),(pc,end+1)):
            with self.assertRaises(ValueError):
                name.install(plain,pointer,limit)
        ref=routes.evidence(routes.REFERENCE,routes.cumin.SHA)
        ref['markers4f/routes.bin']=b'0'*65536
        result,n=routes.expected(ref,[info])
        self.assertEqual(n,2)
        self.assertEqual(result['markers4f/routes.bin'].count(b'1'),len(info['marks']))
        self.assertEqual(result['selector/lookups.tsv'].splitlines()[0x47c].split()[1],b'4F')
        with self.assertRaises(ValueError):
            routes.expected(ref,[dict(info,marks=[pc,pc])])
