import json
import re
import unittest
from tools import clover_check as proof

c=proof.c


class Clover(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.parent()

    def test_sources_and_limits(self):
        image=c.build(self.base)
        self.assertEqual(c.r.sha(image),proof.SHA)
        info=c.event(self.base)
        self.assertEqual(info['events'],proof.EVENTS)
        self.assertEqual(len(set(info['marks'])),38)
        marks={pc for pc in range(c.START,c.STOP)if image[c.p.TABLE+(pc-c.p.LOW)//8]&(1<<(pc%8))}
        self.assertEqual(marks,set(info['marks']))
        ledger=json.loads((c.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(c.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        for (k,(lo,hi)),n in zip(c.NATIVE.items(),c.RECORDS):
            e=ledger['events'][k]
            self.assertEqual([v[0]for v in e['leads']],[n])
            self.assertFalse(e['seen']or e['translated'])
            self.assertEqual(image[lo:hi],self.base[lo:hi])
            at,end=proof.EVENTS[k]
            self.assertEqual(image[end],0)
            length=4 if k in (0x402,0x415)else 1
            self.assertEqual(image[at:at+length],self.base[lo:lo+length])
        self.assertEqual(image[0x53aa00:c.START],self.base[0x53aa00:c.START])

    def test_collisions(self):
        for addr in (c.START,c.STOP-1,c.START-0x400000,*(lo for lo,_,_ in c.READERS),
                     *(c.s.c.t.c.home.slot(k)for k in c.NATIVE),*(lo for lo,_ in c.NATIVE.values())):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                c.build(bad)
        for addr in (c.START,c.STOP-1):
            bad=bytearray(self.base)
            bad[0x1000:0x1004]=bytes([0x22])+addr.to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Occupied palace reference'):
                c.build(bad)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual([len(data['cold']),len(data['cases']),data['full'],data['extra'],data['earlier']],
                         [4,12,43997,11666,6729])
        self.assertEqual(data['cold'][1]['waits'],[['909',10266,10366,10372]])
        self.assertEqual(data['cold'][0]['events'],'400 402 415 402 401 40D 412')
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_different_step_wait_or_words(self):
        d=proof.ROOT/'trial/throne'
        rows=[line.split()for line in (d/'field.tsv').read_text().splitlines()]
        rows[10268][4]='128'
        with self.assertRaisesRegex(ValueError,'Changed throne step'):
            proof.wait(rows,0x909,10243,10366,True)
        rows[10266][5]='53AACB'
        with self.assertRaisesRegex(ValueError,'Changed palace wait'):
            proof.wait(rows,0x909,10243,10366,True)
        im=proof.q.k.v.pixels(proof.ROOT/'trial/416_0/t9151.png')
        with self.assertRaisesRegex(ValueError,'Incorrect palace lettering'):
            proof.ink(im,0x417,'guard')
