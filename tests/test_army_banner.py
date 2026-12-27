import unittest
from tools import lantana as m


class SiegeReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.banner.trial()

    def test_text_and_controls(self):
        self.assertEqual(self.cart,m.read())
        original=m.r.rom_bytes()
        self.assertEqual(self.cart[0x3dc000:0x3dd929],original[0x3dc000:0x3dd929])
        roster=m.a.src.roster(self.cart)
        text={51:'succeeds in storming the castle gate!',
              79:'Battle report! The archers are ready to fire! can now deploy archers!',
              188:'Battle report! The trebuchets are ready to fire! can now deploy trebuchets!'}
        for i,h in m.banner.HOURS.items():
            text[i]=f'succeeded in maintaining the diversion for {h} hours!'
        text[122]+=' The mission is a resounding success!'
        self.assertEqual(set(m.a.samples('display')),set(text))
        self.assertEqual(set(text)&set(m.a.src.LOCAL),{79,188})
        for i,title in text.items():
            plain=m.a.src.TAG.sub(' ',roster[i]['target'])
            self.assertEqual(' '.join(plain.split()),title)

    def test_transfers(self):
        p=m.banner.Pool(m.base.read())
        for i,pc,data in m.a.src.directory(self.cart):
            if i==51:
                m.banner.gate(p,m.a.src.runs(pc,data)[0])
        self.assertEqual(p.variant_count,9)
        for length in range(1,9):
            row=set()
            for j in range(9):
                phase=(length+j)%8
                k=j*16+phase*2
                offset=int.from_bytes(p.variants[k:k+2],'little')
                self.assertEqual(offset%2,1)
                pos=0x580000+offset
                desc=self.cart[pos:pos+16]
                self.assertEqual(desc[0],22)
                size,body,prefix=[int.from_bytes(desc[v:v+2],'little')for v in (10,12,14)]
                self.assertEqual((size+body+prefix)*2,74 if phase==0 else 136)
                row.update(range(desc[1],desc[1]+size//2))
            self.assertEqual(row,set(range(1,26)))

    def test_captures(self):
        samples,shots=m.verify(self.cart)
        self.assertEqual(sum(samples.values()),12685)
        self.assertEqual(shots,88)
        self.assertEqual(sum(m.previous().values()),21025)
