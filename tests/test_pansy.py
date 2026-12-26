import json
import re
import struct
import unittest
from tools import pansy_check as c, primrose

p,run=c.p,c.run


class YarmouthNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.oc.q.apply(primrose.read())
        cls.trial=p.apply(cls.base)

    def test_overlay(self):
        self.assertEqual(p.r.sha(self.base),p.PARENT)
        self.assertEqual(p.r.sha(self.trial),run.SHA)
        edits=p.edits(self.base)
        self.assertEqual(len(edits),13)
        self.assertTrue(all(pc+len(v)<=next_pc for (pc,v),(next_pc,_)in zip(edits,edits[1:])))
        self.assertEqual(self.base[0x3d0000:0x3e0000],self.trial[0x3d0000:0x3e0000])
        for at,end in ((0x680000,0x690000),(0x6a9000,0x6aa000),(0x23700,0x23900)):
            self.assertEqual(self.base[at:end],self.trial[at:end])

    def test_damaged_input(self):
        for pc,data in ((0x6da110,None),(0x2d5004,None),(0x1891a3,None),(0x5ecb67,None),
                        (0x618dbb,None),(0x237cb,None),(0x5eb318,None),(0x3d0b08,None),
                        (0x210010,p.h('af40556d')),(0x210050,p.h('22a391d8')),(0x410005,p.h('ff4f6d0200'))):
            bad=bytearray(self.base)
            if data:
                bad[pc:pc+len(data)]=data
            else:
                bad[pc]^=1
            with self.subTest(pc=hex(pc)), self.assertRaises(ValueError):
                p.edits(bytes(bad))

    def test_masks_and_branches(self):
        for i,(owner,title)in enumerate(((0x154c,'Souffle'),(0x155b,'Robin'))):
            row=struct.unpack_from('<HHH',self.trial,0x6d5100+i*6)
            self.assertEqual(row,(owner,1348+i,0x5200+224*i))
            pos=0x6d0000+row[2]
            self.assertEqual(self.trial[pos:pos+224],p.s.cedar.tiles(title,3))
        self.assertEqual(self.trial[0x6da100:0x6da260],p.s.cedar.tiles('Warbat',5))
        self.assertEqual(self.trial[0x6d5500:0x6d5640],p.lower_mask())
        self.assertEqual(0x18912f+self.trial[0x18912e],0x1891a3)
        self.assertEqual(0x5ecb1f+self.trial[0x5ecb1e],0x5ecb67)
        self.assertEqual(0x618d77+self.trial[0x618d76],0x618dbb)
        for offset,target in ((30,45),(35,53),(40,63),(52,64),(56,64)):
            self.assertEqual(offset+1+self.trial[0x6da000+offset],target)

    @unittest.skipUnless((run.ROOT/'results.json').is_file(),'Needs local Yarmouth recordings')
    def test_capture(self):
        result=c.verify(run.ROOT,self.base,self.trial)
        self.assertEqual(json.loads((run.ROOT/'results.json').read_text()),result)
        self.assertEqual(result['probes']['labels'],6)
        self.assertEqual(result['probes']['other'],23)
        self.assertEqual(sum(sum(result['comparisons'][key]['labels'].values())for key in c.EXPECTED),1478)
        html=c.gallery(run.ROOT,result)
        self.assertEqual(html,(run.ROOT/'index.html').read_text())
        for name in re.findall(r'(?:href|src)="([^"]+)"',html):
            self.assertTrue((run.ROOT/name).is_file(),name)
