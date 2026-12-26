"""The isolated post-Bluebell fix and regressions outside Yarmouth."""
import json
import unittest
from tools import bluebell_battle as b, crocus as c


def dispatch(image,pc,x):
    """Count nominal clocks up to a shared reader, excluding NMI and DMA."""
    clocks=0
    for _ in range(24):
        if pc in (0x5e6c80,0xed5e7d,0x5e62d0,0x5eb3c5,0x6d5405,0xfeaadc):
            return pc,clocks
        if pc==0xffe014:
            # Original Mirage Blade includes the LDA $AC repeated in
            # the old bank. Compare after counting this load (M=0).
            return 0xed60b3,clocks+28
        if pc==0xed60b3:
            return pc,clocks
        i=pc&0x3fffff if pc>=0xc00000 else pc
        fetch=6 if pc>=0xc00000 else 8
        op=image[i]
        if op==0xe0:
            compare=x-int.from_bytes(image[i+1:i+3],'little')
            clocks+=3*fetch
            pc+=3
        elif op in (0x90,0xb0,0xf0,0xd0,0x80):
            take=op==0x80 or {0x90:compare<0,0xb0:compare>=0,0xf0:compare==0,0xd0:compare!=0}[op]
            delta=int.from_bytes(image[i+1:i+2],'little',signed=True)
            pc+=2+(delta if take else 0)
            clocks+=2*fetch+6*int(take)
        elif op in (0x4c,0x5c):
            n=2 if op==0x4c else 3
            target=int.from_bytes(image[i+1:i+1+n],'little')
            pc=target+(pc&0xff0000 if n==2 else 0)
            clocks+=(n+1)*fetch
        elif op in (0x28,0x08,0xea):
            clocks+=fetch+{0x28:20,0x08:14,0xea:6}[op]
            pc+=1
        elif pc in (0xfeaada,0xed60af):
            assert image[i:i+2]==(b.h('a6aa')if pc==0xfeaada else b.h('c5ac'))
            clocks+=2*fetch+(16 if pc==0xfeaada else 8)
            pc+=2
        else:
            raise AssertionError(f'Unexpected instruction at {pc:X}')
    raise AssertionError('Long path')


class BluebellRevision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.read()
        cls.trial=b.apply(cls.base)

    def test_build(self):
        self.assertEqual(b.r.sha(self.trial),b.CROCUS)
        self.assertEqual(self.trial,(b.FINAL/'test.sfc').read_bytes())
        self.assertEqual(self.base[0x2d6070:0x2d6090],self.trial[0x2d6070:0x2d6090])
        self.assertEqual(self.base[0x5eea00:0x5eea40],self.trial[0x5eea00:0x5eea40])
        with self.assertRaises(ValueError):
            b.apply(self.trial)

    def test_guards(self):
        for p,value in ((0x2d6090,None),(0x61828,0xed6168),(0x41122f,0x6da8bc),
                        (0x5ecb80,None),(0x6da8b4,None),(0x1ecb80,None),(0x3eaada,None),
                        (0x2cc76,None),(0x3fe014,None),(0x3a5e16,None)):
            with self.subTest(pc=hex(p)),self.assertRaises(ValueError):
                image=bytearray(self.base)
                if value:
                    image[p:p+5]=value.to_bytes(3,'little')+b'\x05\0'
                else:
                    image[p]^=1
                b.guard(bytes(image))

    def test_unrelated_nominal_clocks(self):
        # Cover all inputs admitted by FA:5E23 and every possible X on the
        # lower dispatcher and the late enemy fallback, including odd X.
        for pc,count,skip in ((0xfa5e55,0x3616,(0x2d9c,0x2dc4)),
                              (0x5ea07d,0x10000,(0x32f6,0x3300)),
                              (0x5ecb1d,0x10000,(0xb10,))):
            for x in range(count):
                if x not in skip:
                    a=dispatch(self.base,pc,x)
                    d=dispatch(self.trial,pc,x)
                    if a!=d:
                        self.fail(f'Changed {pc:06X} source {x:04X}, {a} vs {d}')

    def test_paired_replays(self):
        result=b.verify(b.FINAL,self.base,self.trial)
        self.assertEqual(result,json.loads((b.FINAL/'results.json').read_text()))
        self.assertEqual(result['cpu']['samples'],78)
        self.assertEqual(sum(d['changed']for d in result['tapes'].values()),200)
        self.assertEqual(result['probes']['up']['clocks'][24:],[0]*24)
        self.assertEqual(result['probes']['low']['clocks'][18:],[0]*7)
        self.assertEqual(b.gallery(b.FINAL),(b.FINAL/'index.html').read_text())

    def test_earlier_routes(self):
        info=b.earlier(b.ROOT/'v2',self.trial)
        self.assertEqual(len(info),11)
        self.assertEqual((info['route'],info['fight'],info['walk/trial']),(30977,9187,214724))

    def test_retained_negative_controls(self):
        self.assertEqual(b.negative(),dict(katarina=226,stack=59817,clock=63830,random_cursor=63900))
