import json
import re
import struct
import unittest

from tools import jasmine_check as c

q,j=c.q,c.j


class StaffCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=j.pilot.read()
        cls.trial=q.apply(cls.base)

    def test_placement_and_earlier_rows(self):
        self.assertEqual(j.r.sha(self.trial),q.SHA)
        self.assertEqual(j.r.sha(j.apply(self.base)),j.SHA)
        lut=struct.unpack_from('<256H',self.trial,0x687000)
        self.assertEqual(sum(v>=32768 for v in lut),5)
        for i,v in enumerate(self.base[0x688700:0x688800]):
            if v:
                self.assertEqual(lut[i],v)
        self.assertEqual(self.base[0x689900:0x689a13],self.trial[0x689900:0x689a13])
        self.assertEqual(self.base[0x3d0000:0x3e0000],self.trial[0x3d0000:0x3e0000])
        for src,origin,width,text,_,size,n in j.ROWS.values():
            start=0x687500+(lut[src%256]&255)
            for slot,owner in enumerate(j.OWNERS):
                record=j.p.ROW.unpack_from(self.trial,start+18*slot)
                self.assertEqual(record[:6],(src,owner,origin,width,n-1,0x8a30+2*(origin-0x0404)))
                self.assertEqual(record[7],size)
                k=0x680000+record[6]
                self.assertEqual(self.trial[k:k+n*2],j.p.f.mask(text,width,n))

    def test_staff_has_room_for_all_letters(self):
        src,_,_,text,_,_,n=j.ROWS['staff']
        ink,edge=c.points(text)
        self.assertEqual(len(ink),415)
        self.assertEqual(len([1 for x,y in ink if x>=88]),21)
        self.assertLess(max(x for x,y in ink|edge),(n-16)//2)
        self.assertEqual(self.trial[0x3d0000+src:0x3d0002+src],j.h('20f5'))
        self.assertEqual(self.trial[0x6a915a:0x6a915e],j.h('5c007268'))

    def test_occupied_or_modified(self):
        for at in (0x687000,0x287000,0x6885fd,0x688620,0x689900,0x3d03f0,0x3d2b58,0x687205,0x6a915a):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(pc=hex(at)),self.assertRaises(ValueError):
                q.combined(bad)
        for at,data in ((0x410000,'0070680400'),(0x1234,'bf107268')):
            bad=bytearray(self.base)
            bad[at:at+len(data)//2]=j.h(data)
            with self.assertRaises(ValueError):
                q.combined(bad)

    def test_moving_boundary(self):
        self.assertEqual(c.offset('cycle',87),(False,224))
        self.assertEqual(c.offset('cycle',302),(False,-32))
        self.assertEqual(c.offset('restore',1062),(True,0))
        untouched=bytes(114688)
        with self.assertRaisesRegex(ValueError,'height'):
            c.frame('cycle',102,untouched,b'a'+untouched[1:])
        with self.assertRaisesRegex(ValueError,'ink'):
            i=33*512+100
            c.frame('cycle',102,untouched,untouched[:i]+b'a'+untouched[i+1:])

    def test_outputs(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['ordinary'],data['frames'],data['visible'],len(data['mesen'])),(19586,37581,3593,30))
        self.assertEqual(data['katarina']['restore']['visible'],800)
        self.assertEqual(data['khalid']['restore']['visible'],800)
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for link in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((c.ROOT/link).is_file(),link)
