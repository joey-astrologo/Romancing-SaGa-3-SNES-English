import unittest
from tools import bergenia as b


class TimedArmy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=b.renderer.trial()
        cls.plans=b.cues.plans(cls.cart)

    def test_rebuild(self):
        self.assertEqual(self.cart,b.read())
        section=slice(b.w.src.START,b.w.src.END)
        self.assertEqual(self.cart[section],b.base.read()[section])
        self.assertEqual(set(self.plans),set(b.beats.survey())-{36})
        self.assertEqual(len(self.plans),16)
        self.assertEqual(set(self.plans)&set(b.w.src.LOCAL),{96,236})

    def test_cues(self):
        for end in ('!',':'):
            text='Battle report'+end
            for steps in (6,7):
                parts=b.cues.pulses(181,text,steps)
                self.assertEqual([parts[2],parts[3],parts[4],parts[-1]],['Battle','Battle re','Battle repo',text])
        self.assertEqual(b.cues.pulses(65,'- Radom',8)[5:],['- Ra','- Rad','- Radom'])
        with self.assertRaises(ValueError):
            b.cues.pulses(65,'No one is',6)

    def test_transfers(self):
        cart=self.cart
        def word(p):
            return int.from_bytes(cart[p:p+2],'little')
        four=0
        for i,(records,_)in self.plans.items():
            if i in b.renderer.STANDARD:
                continue
            planes={}
            for pc,row,x,tile,n,mask,short in records:
                pg,lo=divmod(pc-b.w.src.DATA,256)
                ref=word(0x650000+word(0x651200+2*pg)+lo*2)
                self.assertGreaterEqual(ref,0xb000)
                pos=0x650000+2*(0xffff-ref)
                self.assertEqual(cart[pos:pos+2],bytes([row,x]))
                self.assertEqual(word(pos+2),0x2100+tile)
                self.assertEqual(word(pos+10),n*2)
                sizes=[word(pos+14),word(pos+12)]
                self.assertEqual(sum(sizes)*2+4*n,74 if short else 136)
                base=0x6800+8*tile
                if n==4:
                    four+=1
                    # New frames must include every prefix byte needed by this draw.
                    for half in (0,1):
                        start=2*(base+128*half)
                        self.assertEqual(bytes(planes[start+k] for k in range(4)),mask[16*n*half:16*n*half+4])
                for part,size in enumerate(sizes):
                    offset=16 if part and pos>=0x658000 else 4
                    for half in (0,1):
                        addr=word(pos+offset)+half*128
                        src=0x7c0000+word(pos+offset+2+2*half)
                        for k,value in enumerate(cart[src:src+size]):
                            planes[addr*2+k]=value
                image=bytes(planes[2*(base+half*128)+j]for half in (0,1)for j in range(16*n))
                self.assertEqual(image,mask)
        self.assertEqual(four,5)

    def test_guards(self):
        bad=bytearray(b.base.read())
        bad[0x651120]^=1
        with self.assertRaises(ValueError):
            b.renderer.changes(bad)
        with self.assertRaises(ValueError):
            b.renderer.describe(3,8,0,3,240,True)
        with self.assertRaises(ValueError):
            b.renderer.describe(3,8,15,2,100,False)

    def test_playback(self):
        report=b.verify(self.cart)
        self.assertEqual((report['draws'],report['shots']),(440,105))
        self.assertEqual(sum(report['samples'].values())+sum(report['previous']),45395)
        self.assertEqual(set(b.beats.schedule()),set(b.TITLES))
        self.assertIn('Radom',b.player())
