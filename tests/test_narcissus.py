import json
import re
import struct
import unittest
from tools import narcissus_check as c

n=c.n


class RestoredCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=n.parent()
        cls.trial=n.apply(cls.base)

    def test_combined_image(self):
        pilot=n.j.pilot.read()
        self.assertEqual(n.prior.apply(pilot),self.base)
        edits=n.combined(pilot)
        self.assertTrue(all(start+len(data)<=end for (start,data),(end,_)in zip(edits,edits[1:])))
        self.assertEqual(n.yew.join(pilot,pilot,edits),self.trial)
        self.assertEqual(n.r.sha(self.trial),n.SHA)
        self.assertEqual(self.base[0x687500:0x689a20],self.trial[0x687500:0x689a20])
        self.assertEqual(self.base[0x6a9140:0x6a9170],self.trial[0x6a9140:0x6a9170])

    def test_lookup_and_distinct_origins(self):
        old=struct.unpack_from('<256H',self.base,0x687000)
        new=struct.unpack_from('<256H',self.trial,0x686b00)
        self.assertEqual(sum(0<v<32768 for v in new),9)
        self.assertEqual([v for v in old if v>=32768],[v for v in new if v>=32768])
        table=n.j.p.ROW
        for tag,i in c.draw.ROWS.items():
            src,owner,origin,width,length,event,bank=c.draw.CASES[tag]
            first=0x687500+new[src%256]
            rows=[table.unpack_from(self.trial,first+d)for d in (0,18)]
            self.assertTrue(any(x[:4]==(src,owner,origin,width)and x[7]==length for x in rows))
            self.assertEqual(c.META[i][0],src)
        self.assertEqual(self.trial[0x68724a:0x68724c],bytes.fromhex('d0f0'))
        self.assertEqual(self.trial[0x689b0a:0x689b0e],bytes(4))

    def test_reject_changed_inputs(self):
        for at,data in [(0x410000,'006b680400'),(0x4321,'bf209a68')]:
            bad=bytearray(self.base)
            bad[at:at+len(data)//2]=bytes.fromhex(data)
            with self.assertRaises(ValueError):
                n.guard(bad)
        for at in (0x686b00,0x689a20,0x289a20,0x68724b,0x687008,0x688700,0x3d29c8,0x689901,0x6a915a):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(pc=hex(at)),self.assertRaises(ValueError):
                n.guard(bad)

    @unittest.skipUnless((c.ROOT/'results.json').is_file(),'No local Narcissus captures')
    def test_video_and_clocks(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['visible']),(16854,2095))
        self.assertEqual(len(c.draw.ROWS),15)
        self.assertEqual(len(data['clocks']),22)
        for tag in c.draw.ROWS:
            offset,line=data['clocks'][tag]
            self.assertEqual(line,0)
            self.assertLessEqual(abs(offset),54)
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for link in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((c.ROOT/link).is_file(),link)
