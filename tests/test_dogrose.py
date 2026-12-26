"""Check the two Wrapper formations and the older callers of all three dispatchers."""
import json
import unittest

from tools import dogrose_check as q, nigella

d=q.d
ROOT=q.u.FINAL


class Dogrose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=d.a.read()
        cls.image=d.apply(cls.base)

    def test_isolation(self):
        self.assertEqual(d.r.sha(self.base),d.PARENT)
        self.assertEqual(d.r.sha(self.image),d.SHA)
        self.assertEqual(self.image,(ROOT/'test.sfc').read_bytes())
        edits=d.edits(self.base)
        self.assertEqual(len(edits),15)
        self.assertEqual(edits,d.edits(nigella.read()))
        self.assertEqual(d.r.sha(d.apply(nigella.read())),
                         'ba167e641f59e38a3c56a3733f5f122b5a9b675cf2f2677cb08d039fc098a35f')
        for pc in (0x2d6188,0x5eb395,0x618dbf,0x6d5640,0x6da302,0x6da905,0x3d3850,0x3d0f00,0x2cc76):
            changed=bytearray(self.base)
            changed[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                d.edits(bytes(changed))
        with self.assertRaises(ValueError):
            d.apply(self.image)
        for span in (d.h('22 41 57 6d'),d.h('82 02 a3 6d')):
            with self.assertRaises(ValueError):
                d.edits(span+self.base[4:])
        shared=bytearray(self.base)
        shared[0x410000:0x410005]=d.h('30 56 6d 41 56')
        with self.assertRaisesRegex(ValueError,'Event collision'):
            d.edits(bytes(shared))

    def test_timing(self):
        old,new=self.base,self.image
        # Slow-ROM CPX, untaken BEQ, three XBA and two NOP replace
        # six NOP and two zero-distance branches before CLC, LDA $66.
        self.assertEqual(old[0x618d77:0x618d84],d.h('ea'*6+'80008000'+'18a566'))
        self.assertEqual(new[0x618d77:0x618d84],d.h('e0000f f043 ebebeb eaea 18a566'))
        self.assertEqual(6*14+2*22,24+16+3*20+2*14)
        # The upper reader reaches FE:AADC with X already set by C2:CC76.
        self.assertEqual(old[0x6da900:0x6da905],d.h('e09c37 d030'))
        self.assertEqual(old[0x6da935:0x6da93b],d.h('285cdaaafe68'))
        self.assertEqual(new[0x2d6188:0x2d61af],d.h(
            'e09c37 d012 c9fd d007 c23048 5c0ca96d a6aa285cdaaafe e05038 f007 8000285cdcaafe 5cf0a66d'))
        self.assertEqual(24+22+28+32+28,18+18+18+12+18+26+24)
        self.assertEqual(24+16+16+22+28+32,18+12+12+18+28+26+24)
        self.assertEqual(new[0x5eb396:0x5eb3bb],old[0x5eb396:0x5eb3bb])
        self.assertEqual(new[0x2d6070:0x2d6188],old[0x2d6070:0x2d6188])

    def test_old_snow_phase_is_rejected(self):
        first=d.apply(self.base,d.FIRST_PARAMS)
        self.assertEqual(d.r.sha(first),d.FIRST_SHA)
        self.assertEqual(first,(d.ROOT/'aligned/test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Unexpected return names 2'):
            q.assisted(d.ROOT/'aligned',(self.base,first))

    def test_natural_and_assisted(self):
        result=q.verify(ROOT,self.base,self.image)
        self.assertEqual(result,json.loads((ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(ROOT),(ROOT/'index.html').read_text())
        self.assertEqual(result['walk'],dict(frames=214724,changes=2375,first=56594,last=208257))
        self.assertEqual(len(q.ROWS),26)
        self.assertEqual([sum(m[key]for m in result['movies'].values())for key in ('frames','visible','cpu')],
                         [11547,612,149])
        self.assertEqual(len(d.ACTIVE),9)
        self.assertEqual(sum(m['cases']for m in result['assisted'].values()),62)
        self.assertEqual(q.CLOCKS['up'][12:],(0,)*12)
        self.assertEqual(q.CLOCKS['names'][22:],(0,)*16)

    def test_earlier(self):
        self.assertEqual(q.previous(ROOT,self.base,self.image),
                         dict(route=30977,fight=9187,khalid=24851,cold=54350,rush=4110,matador=4110,pierce=4110))

    def test_nigella(self):
        root=d.ROOT/'nigella'
        base=nigella.read()
        self.assertEqual(q.r.sha(q.u.sr.approach()+q.u.sr.s.moves('w50')),
                         '8ffdcd1c7342b6cd6420b777d56eacf2ba051c719368a9969e07dee37d83a027')
        result=q.verify(root,base,d.apply(base))
        self.assertEqual(result,json.loads((root/'results.json').read_text()))
        self.assertEqual(q.gallery(root),(root/'index.html').read_text())
        isolated=json.loads((ROOT/'results.json').read_text())
        for key in ('walk','movies','assisted'):
            self.assertEqual(result[key],isolated[key])
