from unittest import TestCase, skipUnless
from tools import marjoram_intrusion as m, marjoram_intrusion_gear as gear, marjoram_intrusion_town as town

STUDY=m.ROOT/'standalone'


class Intrusion(TestCase):
    def test_waits(self):
        self.assertEqual(len(m.PAGES),13)
        self.assertEqual([k for k,v in m.PAGES.items()if v==((),)],[62684])
        self.assertEqual(len(m.PHOTOS),19)
        self.assertEqual(len(m.points()),19)
        self.assertEqual(len(m.TAPS),22)
        self.assertEqual(m.town()[11789],None)
        self.assertEqual([m.town()[t] for t in range(11790,11794)],[8]*4)
        self.assertEqual([n for n in m.PHOTOS if n not in m.BASEKEYS],[])
        for k,pages in m.PAGES.items():
            for page in pages:
                self.assertLessEqual(len(page),4 if k in m.WIDE else 3)
                for row in page:
                    self.assertLessEqual(m.a.batch.width(row),208 if k in m.WIDE else 128)

    @skipUnless((m.r.WORK/'rs3.sqlite').exists(),'Requires language records and original cartridge')
    def test_steam(self):
        records=m.source()
        self.assertEqual(list(records),list(m.PAGES))
        self.assertEqual(records[62684]['start'],0x3b0b7b)
        self.assertEqual(records[62684]['steam'],['*pause'])
        self.assertEqual(records[62588]['steam'],['What manner of intrusion is this!?'])
        self.assertEqual(records[62742]['start'],0x3b0c1d)
        self.assertEqual(sum(len(p)for p in m.PAGES.values())-2,18)

    @skipUnless((m.f.FINAL/'test.sfc').exists(),'Requires Fennel')
    def test_guard(self):
        base=m.f.read()
        for pc in (m.SLOT,m.START,0x67cb20,0x67a740,0x67a3a9,0x67a506,0x67a206,0x414e2d,0x426f82,0x42716a):
            changed=bytearray(base)
            changed[pc]^=1
            with self.subTest(address=hex(pc)),self.assertRaises(ValueError):
                m.guard(changed,0x67a3a9)

    @skipUnless((m.f.FINAL/'test.sfc').exists(),'Requires Fennel')
    def test_directory(self):
        base=m.f.read()
        self.assertEqual(m.r.sha(base),m.PARENT)
        info=m.event(base)
        self.assertEqual(info['events'],{0x40d:(0x53c300,0x53c9b2)})
        self.assertEqual(len(info['marks']),319)
        self.assertEqual([*info['calls'].values()],[7,6,5,5,0x30])
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual(trial[m.LO:m.HI],base[m.LO:m.HI])
        self.assertEqual(trial[m.SLOT:m.SLOT+5].hex(),'00c353b2c9')
        self.assertEqual(trial[0x67a500:0x67a506],base[0x67a500:0x67a506])
        self.assertEqual(trial[0x67a506:0x67a508].hex(),'b2c9')
        self.assertEqual([pc for pc in range(m.START,m.END)
                          if trial[0x67a740+(pc-m.START)//8]&(1<<(pc%8))],info['marks'])
        self.assertEqual([0x420000+k for k in range(65536)
                          if (base[0x414000+k//8]^trial[0x414000+k//8])&(1<<(k%8))],list(m.OLD))
        self.assertTrue(all(trial[p]==0x2c for _,_,p in info['waits']))
        self.assertEqual(trial[0x53c9a4:0x53c9b2],base[0x4271a5:0x4271b3])
        with self.assertRaises(ValueError):
            m.apply(trial)

    @skipUnless((STUDY/'prepare-trial/katarina/field.tsv').exists(),'Requires 40D replays')
    def test_routes(self):
        b=m.f.read()
        results=m.verify(STUDY,b,m.apply(b))
        cases=results['cases']
        self.assertEqual(cases['control']['names'],11)
        self.assertEqual(cases['normal']['arrest'],10738)
        self.assertEqual(cases['unchanged']['arrest'],10827)
        self.assertEqual(cases['slow']['arrest'],12297)
        self.assertEqual([sum(cases[k][key]for k in m.CASES)for key in ('ink','gaps')],[354,30])

    @skipUnless((gear.ROOT/'protected-english/t10738.bin').exists(),'Requires storage traces')
    def test_gear(self):
        self.assertEqual(gear.verify(),4)

    @skipUnless((town.ROOT/'trial/trace.tsv').exists(),'Requires the paired inn walk')
    def test_town(self):
        self.assertEqual(town.verify(),dict(ticks=34700,party=25380,after=22667,clock=9,pictures=12))
