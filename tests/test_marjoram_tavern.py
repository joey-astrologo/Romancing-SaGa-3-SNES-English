import unittest
from tools import marjoram_tavern as m


class Khalid(unittest.TestCase):
    def test_exact_pages(self):
        self.assertEqual(list(m.PAGES),list(m.LINES))
        self.assertEqual(len(m.LINES),28)
        self.assertEqual(len(set(m.PAGES)-set(m.OLD_LINES)),22)
        self.assertEqual(sum(map(len,m.PAGES.values())),39)
        self.assertEqual(len(m.POINTS),41)
        self.assertEqual(len(m.TICKS),38)

    def test_tape_detection(self):
        cart=bytearray(m.SLOT+5)
        self.assertEqual(m.presses(cart),{})
        cart[m.SLOT:m.SLOT+3]=bytes.fromhex('00d753')
        tape=m.presses(cart)
        self.assertEqual(min(tape),1228)
        self.assertEqual(max(tape),3125)
        self.assertEqual(sum(key==8 for key in tape.values()),4*15)
        self.assertEqual(m.presses(cart,540),{t+540:k for t,k in tape.items()})


@unittest.skipUnless((m.f.FINAL/'test.sfc').exists()and (m.r.WORK/'rs3.sqlite').exists(),'Local Fennel and Steam')
class SourceAndProgram(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.f.read()
        cls.image=m.apply(cls.base)
        cls.info=m.event(cls.base)

    def test_all_sources(self):
        src=m.source(self.base)
        m.wording(src)
        self.assertEqual([k for k,v in src.items()if v['status']!='unique_candidate'],
                         [59313,59339,59386,59405,59420,59445,59476,59488,59502,59512])
        self.assertEqual(src[59445]['english'],'Khalid!')
        self.assertIn('Akbar Pass and then on to Ryblov.',src[59488]['english'])
        self.assertEqual((src[59420]['start'],src[59420]['end']),(0x3c16d7,0x3c16d8))
        src[59445]['english']='Khalid'
        with self.assertRaises(ValueError):
            m.wording(src)

    def test_marker_and_name_layout(self):
        self.assertEqual(m.r.sha(self.image),m.MANUAL)
        self.assertEqual(len(self.info['waits']),27)
        self.assertEqual(len(self.info['marks']),357)
        self.assertEqual(len(self.info['calls']),4)
        self.assertEqual(self.info['events'],{0x847:(0x53d700,0x53de7f)})
        self.assertEqual(self.image[m.STOCK:m.END],self.base[m.STOCK:m.END])
        self.assertEqual(self.image[m.OLD:m.LIMIT],self.base[m.OLD:m.LIMIT])
        self.assertEqual(self.image[0x67a500:0x67a504],self.base[0x67a500:0x67a504])
        self.assertEqual(self.image[0x67d529:0x67d52d],bytes.fromhex('5c2a2154'))
        marks=[0x53c300+i*8+j for i,v in enumerate(self.image[0x67a740:0x67ab60]) for j in range(8)if v&(1<<j)]
        self.assertEqual(marks,self.info['marks'])
        for pc,row in self.info['calls'].items():
            self.assertEqual(self.image[pc-2:pc],bytes(m.RAW[row][:2]))
        self.assertTrue(all(self.image[p]==0x2c for _,_,p in self.info['waits']))

    def test_timed_closing(self):
        timed=m.apply(self.base,manual=False)
        self.assertEqual(m.r.sha(timed),m.TIMED)
        other=m.event(self.base,manual=False)
        self.assertEqual(self.info['waits'][:-4],other['waits'])
        self.assertEqual(self.info['calls'],other['calls'])
        self.assertEqual(self.info['waits'][-1][:2],(59545,0))

    def test_reject_collisions(self):
        for at in (m.SLOT,m.STOCK,m.OLD,m.START,0x67a740,0x67a206,0x67a3a9,0x67d500,
                   0x67d608,0x3d1f28,0x3d14a0,0x2a745a+6):
            copy=bytearray(self.base)
            copy[at]^=1
            with self.subTest(address=hex(at)),self.assertRaises(ValueError):
                m.event(copy)
        copy=bytearray(self.base)
        copy[0x1a10:0x1a14]=bytes.fromhex('2201d753')
        with self.assertRaisesRegex(ValueError,'reference'):
            m.guard(copy)

    @unittest.skipUnless((m.ROOT/'long/field.tsv').exists(),'Local controller evidence')
    def test_recorded_opening(self):
        report=m.verify(m.ROOT,self.base,self.image)
        self.assertEqual(report['frames'],27700)
        self.assertEqual(report['later'],9)
        self.assertEqual(report['ink'],62)
        self.assertEqual(report['cases']['manual'],dict(reads=4,pauses=27,transfer=3518))
        self.assertEqual(report['cases']['timed'],dict(reads=4,pauses=23,transfer=3518))
        self.assertEqual(report['cases']['slow']['transfer'],3997)
        for name in m.NAMES:
            self.assertEqual(report['cases'][name]['reads'],3)
        self.assertEqual(m.fade(m.ROOT),22)
