"""Natural and alternate-position tests for the B4A width fallback."""
import json
import unittest
from tools import campanula_palace as p, lily, acacia


class PalaceMiss(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=lily.build('battle')
        cls.image=p.apply(cls.base)

    def test_build(self):
        self.assertEqual(p.r.sha(self.image),p.SHA)
        self.assertEqual(self.image,(p.ROOT/'test.sfc').read_bytes())
        self.assertEqual(p.order.apply(self.base),lily.read())
        self.assertEqual(p.r.sha(p.apply(acacia.read())),
                         'e339d356d835b81ebc36da0ac50f24c20bf981835e0a287bbc003f768c912381')
        for cart in (p.r.rom_bytes(),lily.parent.read(),self.base,acacia.read()):
            p.available(cart)

    def test_reject_readers(self):
        for a,b in p.SPARE:
            image=bytearray(self.base)
            image[0x7d5000:0x7d5003]=((a+b)//2).to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Existing pointer'):
                p.available(bytes(image))
            image=bytearray(self.base)
            image[a if a>>16==0x6a else a%4194304]^=1
            with self.assertRaises(ValueError):
                p.available(bytes(image))
        image=bytearray(self.base)
        image[0x410000:0x410005]=bytes.fromhex('5463ed5963')
        with self.assertRaises(ValueError):
            p.available(bytes(image))

    def test_paths(self):
        cart=self.image
        self.assertEqual(cart[0x68862f:0x688633],p.h('5c606bed'))
        self.assertEqual(cart[0x2d6350:0x2d6367],self.base[0x19e503:0x19e51a])
        for pc,dest in ((0x2d6b69,0x2d6b28),(0x2d6be0,0x2d6be6),
                        (0x6a9ba2,0x6a9b60),(0x6a9b60,0x6a9ba9),
                        (0x6a9b69,0x6a9ba9),(0x6a9b6b,0x6a9ba4)):
            delta=int.from_bytes(cart[pc+1:pc+2],'little',signed=True)
            self.assertEqual(pc+2+delta,dest,hex(pc))
        self.assertEqual(cart[0x2d6b35:0x2d6b39],p.h('5c5063ed'))
        self.assertEqual(cart[0x2d6be6:0x2d6bea],p.h('5c00de5b'))

    def test_original_drift(self):
        dirs=[t.FINAL/'routes/narcissus/third'for t in (lily.parent,lily)]
        def changes(filename,col):
            logs=[(d/filename).read_bytes().splitlines()for d in dirs]
            self.assertEqual(len(logs[0]),len(logs[1]))
            dif=[]
            for a,b in zip(*logs):
                if a!=b:
                    x,y=a.split(),b.split()
                    self.assertEqual(x[:col]+x[col+1:],y[:col]+y[col+1:])
                    dif.append(int(x[0]))
            return dif
        self.assertEqual(changes('boss.tsv',4),[24486,24497,24568])
        times=changes('field.tsv',13)
        self.assertEqual((times[0],len(times)),(24486,113))
        self.assertEqual((dirs[0]/'screens.z').read_bytes(),(dirs[1]/'screens.z').read_bytes())

    def test_controller_regressions(self):
        counts=p.palace_routes(p.ROOT,self.image,lily.parent.FINAL/'routes',lily.FINAL/'katarina/base')
        self.assertEqual((len(counts),counts['narcissus/third'],counts['long']),(11,2827,5827))

    def test_assisted(self):
        images=(p.r.sha(self.base),p.SHA)
        for mode,total in [('initial',57),('restore',78)]:
            summary=p.draws(p.ROOT,images,mode)
            self.assertEqual(p.r.sha(json.dumps(summary,sort_keys=True).encode()),p.TIMING[mode])
            self.assertEqual((summary['requests'],summary['translated']),(total,8))
            if mode=='initial':
                self.assertNotIn('late',summary['clock_shifts'])
                self.assertNotIn('slicepalace',summary['clock_shifts'])
            else:
                self.assertEqual(summary['clock_shifts']['late'],[[480,0]])

    def test_journey(self):
        report=p.verify(p.ROOT,self.base,self.image)
        self.assertEqual(report,json.loads((p.ROOT/'results.json').read_text()))
        self.assertEqual(p.render(p.ROOT,report),(p.ROOT/'index.html').read_text())
        self.assertEqual([report[k] for k in ('journey','earlier_frames','ordinary_lists','changed_ram','video','changed_video')],
                         [169771,130002,18,529,2455,1382])
