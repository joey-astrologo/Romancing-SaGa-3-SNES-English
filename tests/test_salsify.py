import json
import re
import unittest
from tools import salsify_check as proof

p=proof.p


class Salsify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.parent()

    def test_source_and_placement(self):
        image=p.build(self.base)
        self.assertEqual(p.r.sha(image),proof.SHA)
        info=p.event(self.base)
        self.assertEqual(info['events'],{0x908:(0x53a8e8,0x53a9dc)})
        self.assertEqual(len(set(info['marks'])),36)
        self.assertEqual(len(info['starts']),4)
        a,b=info['waits']
        self.assertEqual(image[p.START:p.START+21],self.base[0x3c576a:0x3c577f])
        self.assertEqual(image[a:a+12],self.base[0x3c5788:0x3c5794])
        self.assertEqual(image[b:b+10],self.base[0x3c57a0:0x3c57aa])
        self.assertEqual(image[0x3c576a:0x3c5900],self.base[0x3c576a:0x3c5900])
        self.assertEqual(image[p.TABLE:p.TABLE+0x176],self.base[0x5d1100:0x5d1276])
        self.assertEqual(image[0x5d1100:0x5d1280],self.base[0x5d1100:0x5d1280])
        self.assertEqual(image[0x5d1021:0x5d1024],p.TABLE.to_bytes(3,'little'))
        self.assertEqual(image[0x5d1006:0x5d1008],p.h('60b3'))
        addresses={i for i in range(p.OLD,p.HIGH)if image[p.TABLE+(i-p.LOW)//8]&(1<<(i%8))}
        self.assertEqual(addresses,set(info['marks']))
        ledger=json.loads((p.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(p.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(ledger['events'][0x908]['seen'])
        self.assertEqual([v[0]for v in ledger['events'][0x908]['leads']],p.RECORDS)

    def test_collisions(self):
        for addr in (0x3c576a,0x3c5780,0x3c5792,0x3c57a0,0x3c57a9,0x5d1006,0x5d1021,0x5d1100,0x5d1275,
                     p.s.c.t.c.home.slot(0x908),*[addr for lo,hi,_ in p.AREAS for addr in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                p.build(changed)
        for addr in (p.TABLE,p.START):
            changed=bytearray(self.base)
            changed[0x1000:0x1004]=bytes([0x22])+addr.to_bytes(3,'little')
            with self.subTest(address=hex(addr)),self.assertRaisesRegex(ValueError,'Occupied throne reference'):
                p.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],len(data['voices']),len(data['redirects'])),(273954,4606,8,3))
        self.assertEqual([r['returned']for r in data['cold']],[136652,136952])
        self.assertEqual(data['pub'],{'pairs':19,'frames':32232,'pictures':97})
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_wrong_timing_and_reply(self):
        folder=proof.ROOT/'branches/trial/3'
        rows,_=proof.capture(folder,proof.SHA,'yes',3,False)
        rows[136441-proof.t.SEAT][4]='128'
        with self.assertRaisesRegex(ValueError,'Changed seat movement'):
            proof.animation(rows,0,True,3)
        rows[136455-proof.t.SEAT][5]='53A930'
        with self.assertRaisesRegex(ValueError,'Changed seated hold'):
            proof.animation(rows,0,True,3)
        im=proof.q.k.v.pixels(folder/'t136625.png')
        with self.assertRaisesRegex(ValueError,'Different lettering'):
            proof.q.ink(im,(48,39),[p.LINE,p.REPLIES[0]])
