"""Regression coverage for two alternative Yarmouth formations."""
import json
import re
import unittest

from tools import jonquil_battle_check as c

v=c.v


class JonquilActions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=v.j.read()
        cls.image=v.apply(cls.control)

    def test_identity_and_targets(self):
        image=self.image
        self.assertEqual(v.r.sha(image),v.SHA)
        self.assertEqual(image[0x3a5e69:0x3a5e6e],v.h('e0c52d b0d8'))
        self.assertEqual(image[0x5eea09]+0x5eea0a,0x5eea36)
        self.assertEqual(image[0x6d5404]+0x6d5405,0x6d5477)
        self.assertEqual(image[0x6d5412]+0x6d5413,0x6d5477)
        for src,dst in ((0x5eea36,0x6e3502),(0x6da846,0x6e3580),(0x6d5477,0x6e3600)):
            self.assertEqual(image[src:src+4],bytes([0x5c])+dst.to_bytes(3,'little'))
        edits=v.edits(self.control)
        for (pc,data),(other,_)in zip(edits,edits[1:]):
            self.assertLessEqual(pc+len(data),other)
        with self.assertRaises(ValueError):
            v.apply(image)

    def test_storage_and_readers(self):
        for addr,content in ((0x3a5e69,None),(0x5eea30,None),(0x6da844,None),(0x6d5478,None),
                             (0x6e3503,None),(0x2e4640,None),(0x3d3300,None),(0x3d0b10,None),
                             (0x6daa1a,None),(0x2f2f60,None),(0x5050,'bf12356e'),(0x5050,'02426e'),
                             (0x410000,'ff346e0200')):
            bad=bytearray(self.control)
            if content:
                bad[addr:addr+len(content)//2]=v.h(content)
            else:
                bad[addr]^=1
            with self.subTest(address=addr,content=content),self.assertRaises(ValueError):
                v.guard(bytes(bad))

    def test_pixels_and_padding(self):
        self.assertEqual(len(c.ROWS),8)
        for _,_,text,actor,lo,hi,top,left,right in c.ROWS:
            ink,outline=v.w.p.oc.c.points(text)
            self.assertEqual(hi-lo-(max(x for x,y in ink)-min(x for x,y in ink)+1),left+right)
            self.assertIn(right-left,(0,1))
            self.assertTrue(outline)
        for group,tiles in c.masks().items():
            self.assertEqual([len(x)//2 for x in tiles],[n for off,n in c.MASKS[group]])
        self.assertEqual(v.strike()[-16:],bytes.fromhex('fc84')*8)

    def test_live_controls(self):
        probes=c.assisted(v.FINAL,self.control,self.image)
        self.assertEqual(sum(row['cases']for row in probes.values()),57)
        self.assertEqual(sum(row['active']for row in probes.values()),7)
        self.assertEqual(probes['up']['clocks'][:4],[0,2,0,0])
        self.assertEqual(probes['low']['clocks'][:3],[0,16,0])
        self.assertEqual(probes['up']['clocks'][24:29],[0]*5)
        self.assertEqual(probes['low']['clocks'][-3:],[0]*3)

    def test_paired_controller_replay(self):
        result=c.verify()
        self.assertEqual(result,json.loads((v.FINAL/'results.json').read_text()))
        self.assertEqual(result['cpu']['samples'],78)
        self.assertEqual(sum(item['changed']for item in result['tapes'].values()),200)
        html=c.gallery(v.FINAL)
        self.assertEqual(html,(v.FINAL/'index.html').read_text())
        self.assertEqual(len(set(re.findall('src="([^"]+.png)"',html))),12)

    def test_original_palace_tapes(self):
        from tools import marigold_robin_check as palace
        rows=palace.palace(v.ROOT/'prior',self.image,v.j.FINAL,v.j.SHA)
        self.assertEqual(set(rows),{'second','third','short','before','after'})
