import json
import re
import unittest
from tools import iris_check as c

i=c.i


class Iris(unittest.TestCase):
    def test_reader_isolation(self):
        base=i.parent()
        cart=i.build(base)
        self.assertEqual(i.r.sha(cart),i.SHA)
        self.assertEqual(cart[0x555f43:0x555f45],bytes.fromhex('d0ab'))
        self.assertEqual(0x555f45+int.from_bytes(cart[0x555f44:0x555f45],'little',signed=True),0x555ef0)
        self.assertEqual(cart[0x555200:0x555eb8],base[0x555200:0x555eb8])
        self.assertEqual(cart[0x556200:0x557680],base[0x556200:0x557680])
        allowed=[(0x555ef0,0x555f40),(0x555f44,0x555f45),(0x556150,0x556179)]
        for pos in (0xffdc,0x40ffdc):
            allowed.append((pos,pos+4))
        cursor=0
        for lo,hi in sorted(allowed):
            self.assertTrue(cart[cursor:lo]==base[cursor:lo],hex(cursor))
            cursor=hi
        self.assertTrue(cart[cursor:]==base[cursor:])

    def test_reject_wrong_parent(self):
        base=bytearray(i.parent())
        for addr in (0x555ef0,0x555f44,0x556150,0x556200,0x55603f):
            base[addr]^=1
            with self.assertRaisesRegex(ValueError,'Wrong Poppy'):
                i.build(base)
            base[addr]^=1

    def test_replays(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual([v['firstContact']for v in data['walks']],[[19651,19651],[20583,20945],[21987,21987]])
        self.assertEqual(sum(v['frames']for v in data['walks']),105210)
        self.assertTrue(all(v['pixels']==[2202,1651,1123,703,762,1807]for v in data['walks']))
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',page)
            else:
                self.assertTrue((c.ROOT/url).is_file(),url)

    def test_reject_old_letters_or_missing_hold(self):
        d=c.ROOT/'trial/ordinary'
        for j,n in enumerate(c.SHOTS,1):
            with self.assertRaisesRegex(ValueError,'Incorrect name pixels'):
                c.lettering(c.ROOT/f'control/ordinary/t{n}.png',j)
        rows=[v.split()for v in (d/'field.tsv').read_text().splitlines()]
        c.holds(rows,0,True)
        rows[12252][5]='555318'
        with self.assertRaisesRegex(ValueError,'Changed speech holds'):
            c.holds(rows,0,True)
