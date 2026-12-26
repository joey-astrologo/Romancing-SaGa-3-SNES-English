import json
import re
import unittest

from tools import redbud_wave_check as c

w=c.w


class WarbatActions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=w.base.read()
        cls.cart=w.apply(cls.source)

    def test_identity_and_spans(self):
        self.assertEqual(w.r.sha(self.cart),w.SHA)
        edits=w.edits(self.source)
        self.assertEqual([pos for pos,_ in edits],[0x5ea004,0x5ea07d,0x5ed304,0x5ed354,
                                                  0x6da810,0x6da900,0x6daa10,0x6dac00])
        self.assertTrue(all(a+len(v)<=b for (a,v),(b,_)in zip(edits,edits[1:])))
        for start,end in ((0x3d0000,0x3e0000),(0x6da000,0x6da800),(0x6dada0,0x6db000)):
            self.assertEqual(self.source[start:end],self.cart[start:end])
        for pos,target,jump in [(0x5ea004,0x5ea07d,0x6da810),(0x5ed304,0x5ed354,0x6da900)]:
            self.assertEqual(self.cart[pos-1],0xd0)
            self.assertEqual(pos+1+self.cart[pos],target)
            self.assertEqual(self.cart[target:target+4],b'\x5c'+jump.to_bytes(3,'little'))

    def test_guard(self):
        for pc,data in [(0x5ea07d,None),(0x5ed300,None),(0x6da800,None),(0x2daa10,None),(0x3d379c,None),
                        (0x3d32f6,None),(0x2f4820,None),(0x410000,w.h('ffa76d0200')),
                        (0x005040,w.h('bf23a96d')),(0x005040,w.h('7da05e'))]:
            bad=bytearray(self.source)
            if data:
                bad[pc:pc+len(data)]=data
            else:
                bad[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                w.guard(bytes(bad))

    def test_wide_masks(self):
        for i,(_,_,_,_,cells,width,gaps)in enumerate(w.ROWS):
            ink=w.layout(i)
            self.assertEqual(width-cells*16,40)
            self.assertEqual((min(x for x,y in ink)+2,width-1-max(x for x,y in ink)),gaps)
            mask=w.tiles(i)
            self.assertEqual(len(mask),4*width+64)
            for row in (0,len(mask)//2):
                end=row+len(mask)//2
                self.assertEqual(mask[end-16:end],w.h('fc84')*8)
            actual=set()
            for x in range(-2,width):
                for y in range(16):
                    index=y//8*(len(mask)//2)+16+x//8*16+2*(y%8)
                    color=sum(((mask[index+j]>>(7-x%8))&1)<<j for j in (0,1))
                    if color==1:
                        actual.add((x,y))
            self.assertEqual(ink,actual)

    @unittest.skipUnless((c.run.ROOT/'results.json').exists(),'Needs local battle captures')
    def test_both_emulators(self):
        root=c.run.ROOT
        result=c.verify(root,self.source,self.cart)
        self.assertEqual(json.loads((root/'results.json').read_text()),result)
        self.assertEqual((root/'index.html').read_text(),c.gallery(root))
        self.assertEqual(result['draws']['master_clocks'][:2],[0,-6])
        self.assertEqual(result['draws']['line_shifts'],{'7':1})
        self.assertEqual(result['draws']['other'],18)
        self.assertEqual(sum(sum(result['runs'][key]['visible'].values())for key in c.WINDOWS),245)
        self.assertEqual(result['cold']['cpu_samples'],16)
        for name in re.findall(r'(?:href|src)="([^"]+)"',c.gallery(root)):
            self.assertTrue((root/name).is_file(),name)
