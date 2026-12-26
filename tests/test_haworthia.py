"""Cold battle, camp route and transfer checks for Id Break and Aim."""
from pathlib import Path
import json
import unittest
from tools import haworthia_check as q

u,h=q.u,q.h


class Haworthia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=u.c.read()
        cls.trial=h.apply(cls.base)

    def test_recipe(self):
        self.assertEqual(q.r.sha(self.base),'beecfab80bb908c1246ed76fbdf70664e56566822a22ba1119e16037175cdf19')
        self.assertEqual(q.r.sha(self.trial),u.SHA)
        changes=h.edits(self.base)
        self.assertEqual([(hex(a),len(z))for a,z in changes],[
            ('0x2a0fc5',4),('0x2d61b0',81),('0x5ef8f0',4),('0x6dbe10',448),('0x6dbfd0',352),
            ('0x6e5440',142),('0x6e5500',39),('0x6e5560',51),('0x6e55c0',65)])
        self.assertEqual(self.trial[0x2d6201:0x2d6260],self.base[0x2d6201:0x2d6260])
        self.assertEqual(self.trial[0x2d6000:0x2d61b0],self.base[0x2d6000:0x2d61b0])
        with self.assertRaises(ValueError):
            h.apply(self.trial)

    def test_caller_and_storage_guards(self):
        for off in (0x2cc1a,0x2a0fc5,0x2d61b0,0x2d6200,0x5ef8f1,0x3d2ce8,0x3d2c2a,
                    0x6dbfd0,0x6e5500,0x2e5440):
            copy=bytearray(self.base)
            copy[off]^=1
            with self.subTest(off=hex(off)),self.assertRaises(ValueError):
                h.guard(copy)
        for form in ('5c b1 61 ed','af 40 54 6e','5c ee be 6d','bf 15 c0 6d'):
            with self.assertRaises(ValueError):
                h.guard(h.h(form)+self.base[4:])
        copy=bytearray(self.base)
        copy[0x410000:0x410005]=h.h('00 61 ed b1 61')
        with self.assertRaisesRegex(ValueError,'Event overlap'):
            h.guard(copy)

    def test_branches(self):
        # These offsets are relative to the start of the fast filter.
        code=h.pivot()
        for src,first in ((3,'5c f0 f8 5e'),(8,'af 1b d5 7e'),(13,'ea5c0ff95e'),
                          (18,'eaeac5aa5c4be5d9'),(26,'5c40546e')):
            start=src+2+int.from_bytes(code[src+1:src+2],'little',signed=True)
            self.assertEqual(code[src],0xf0)
            self.assertTrue(code[start:].startswith(h.h(first)))
        with self.assertRaisesRegex(ValueError,'out of range'):
            h.link(bytearray(h.h('d000')),0,130)
        # Only those two valid ten-byte entries have the selected low bits.
        self.assertEqual([k for k in range(0x27c0,0x3200,10) if k&0xff3d==0x2c28],
                         [0x2c2a,0x2ce8])

    def test_placement(self):
        for i,row in enumerate(h.ROWS):
            ink=h.d.points(row[4],row[7])
            left,right,_=q.WINDOWS[i]
            last=max(x for x,y in ink)
            self.assertEqual(last,row[7])
            self.assertEqual((min(x for x,y in ink)-left,right-1-last),q.GAPS[i])
            self.assertEqual(last-1-max(x for x,y in ink if x!=last),3)

    def test_same_cold_controls(self):
        data=q.verify(u.ROOT,self.base,self.trial)
        self.assertEqual(data,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(u.ROOT),(u.ROOT/'index.html').read_text())
        self.assertEqual(data['field'],dict(frames=169771,residual=1391,camp=2068,cpu=7))
        self.assertEqual(data['battle'],dict(frames=11290,visible=260,buffers=288,turns=8,samples=80,active=list(q.PHASES)))
        self.assertEqual(len(data['calls']),29)
        self.assertTrue(all(data['calls'][k]==0 for k in u.PREVIOUS))
        self.assertEqual((u.ROOT/'control/cold/field.tsv').read_bytes(),
                         (u.c.FINAL/'battle/trial/cold/field.tsv').read_bytes())

    def test_old_timing_rejected(self):
        rows=[(h.ROOT/tag/'frames/field.tsv').read_text().splitlines()for tag in ('baseline','aligned')]
        different=next(a.split()[0]for a,b in zip(*rows)if a.split()[:13]!=b.split()[:13])
        self.assertEqual(different,'160902')
        self.assertEqual((h.ROOT/'aligned/test.sfc').read_bytes(),h.apply(self.base,(229208,153340)))
