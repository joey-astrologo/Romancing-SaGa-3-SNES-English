import json
import re
import unittest
from tools import orchid_check as c

q=c.q


class ThroneSpeech(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.parent()
        cls.cart=q.build(cls.base)

    def test_reader_and_strips(self):
        self.assertEqual(q.r.sha(self.cart),q.SHA)
        self.assertEqual(self.cart[0x5ef919:0x5ef9fa],self.base[0x5ef919:0x5ef9fa])
        for i,row in enumerate(q.ROWS):
            src=0x680000+row[-1]
            self.assertEqual(self.cart[src:src+2*row[-3]],q.tiles(i))
            self.assertEqual(self.cart[0x3d0000+row[0]:0x3d000a+row[0]],self.base[0x3d0000+row[0]:0x3d000a+row[0]])
        for y in range(16):
            j=q.d.center.at(120,y,256)
            self.assertEqual(q.tiles(0)[j:j+2],b'\x02\xff')

    def test_reject_collision(self):
        for pc in [a for a,z,s in q.AREA]+[0x1edea1,0x5ef906,0x2cc1a,0x2cc25,0x3d2b8a,0x3d286a]:
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                q.edits(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=q.h('bf209d68')
        with self.assertRaisesRegex(ValueError,'speech reference'):
            q.edits(bad)

    def test_pixels_and_punctuation(self):
        for i,row in enumerate(q.ROWS):
            raw=bytearray(c.PAPER*(224*256))
            top=(row[2]>>8)*8-1
            with self.assertRaisesRegex(ValueError,'original mark'):
                c.paint(raw,i)
            for y in q.d.center.MARK:
                pos=(y+top)*512+row[6]*2
                raw[pos:pos+2]=c.INK
            new=c.paint(raw,i)
            self.assertEqual({(i%256,i//256-top)for i in range(256*224)if new[2*i:2*i+2]==c.INK},
                             q.d.points(row[4],row[7]))
            raw[top*512+2*c.q.PAPER[i][0]]=0
            with self.assertRaisesRegex(ValueError,'bubble color'):
                c.paint(raw,i)

    def test_replays(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual([data[k]for k in ('victory','town','khalid','frames','windows','visible','memory')],
                         [30977,34700,76480,8449,12,389,6431])
        self.assertEqual(list(c.VISIBLE.values()).count(0),224)
        self.assertEqual(list(c.VISIBLE.values()).count(1),165)
        self.assertEqual(len(data['clocks']),13)
        self.assertEqual({k for k,v in data['clocks'].items()if not v},{'snake','slash','moon','speed','alarm'})
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for link in re.findall(r'(?:src|href)="([^"]+)"',page):
            self.assertTrue(('id="'+link[1:]+'"'in page)if link.startswith('#')else (c.ROOT/link).is_file(),link)
