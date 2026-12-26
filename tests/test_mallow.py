import json
import re
import unittest
from tools import mallow_check as proof

m=proof.m


class Mallow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.parent()

    def test_placement(self):
        image=m.build(self.base)
        self.assertEqual(m.r.sha(image),proof.SHA)
        info=m.event(self.base)
        self.assertEqual(info['events'],{0x909:(0x53aa00,0x53aacd),0x90a:(0x53aace,0x53abc2),
                                         0x90b:(0x53abc3,0x53ac30)})
        self.assertEqual(len(set(info['marks'])),83)
        self.assertEqual(image[0x3c576a:0x3c5900],self.base[0x3c576a:0x3c5900])
        self.assertEqual(image[0x53ac15:0x53ac30],self.base[0x3c584a:0x3c5865])
        self.assertEqual(image[0x53aac5:0x53aacd],self.base[0x3c57c0:0x3c57c8])
        self.assertEqual(image[0x5d1006:0x5d1008],m.h('00aa'))
        self.assertEqual(image[0x5d3030:0x5d3034],m.h('5c00c36a'))
        marks={pc for pc in range(m.START,m.p.HIGH)if image[m.p.TABLE+(pc-m.p.LOW)//8]&(1<<(pc%8))}
        self.assertEqual(marks,set(info['marks']))
        ledger=json.loads((m.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(m.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        for k in m.NATIVE:
            self.assertFalse(ledger['events'][k]['translated'])
        self.assertEqual([v[0]for v in ledger['events'][0x90b]['leads']],m.RECORDS[2:])

    def test_collisions(self):
        for addr in (0x3c57aa,0x3c5826,0x3c5864,0x5d1006,0x5d3004,0x5d3030,0x67a220,m.p.TABLE,
                     *(m.s.c.t.c.home.slot(k)for k in m.NATIVE),*[a for lo,hi,_ in m.AREAS for a in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                m.build(changed)
        for addr in (m.START,0x5d3030,0x6ac300):
            changed=bytearray(self.base)
            changed[0x1000:0x1004]=bytes([0x22])+addr.to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Occupied throne reference'):
                m.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((len(data['tests']),data['frames'],data['screens']),(13,6729,22))
        self.assertEqual([v['outcome']for v in data['tests'][:6]],[136527,136893,136678,136530,136530,136678])
        self.assertEqual(data['earlier'],dict(cold=273954,voices=4216,pub=dict(pairs=19,frames=32232,pictures=97)))
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_step_highlight_overflow(self):
        rows=proof.capture(proof.ROOT/'trial/awe/183/stock',proof.SHA,'awe',183,'stock')
        rows[51][4]='128'
        with self.assertRaisesRegex(ValueError,'Wrong step back'):
            proof.timing(rows,'awe',183,'stock',True)
        im=proof.q.k.v.pixels(proof.ROOT/'trial/rest/183/stock/t136496.png')
        with self.assertRaisesRegex(ValueError,'Wrong work menu'):
            proof.choice(im,0)
        with self.assertRaisesRegex(ValueError,'Edited name overflow'):
            m.p.c.c.draw_name(bytearray(),m.REACTION[0]+'W',5,8,lambda _:None,lambda _:None,names=m.p.c.NAMES)
