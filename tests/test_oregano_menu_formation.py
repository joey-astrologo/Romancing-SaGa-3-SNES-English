import unittest

from tools import oregano_menu_formation as f, parsley


@unittest.skipUnless((parsley.FINAL/'test.sfc').is_file(),'Local Parsley image')
class ArmyFormation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=f.menu.apply(parsley.read())
        cls.trial=f.apply(cls.base)
        cls.guarded=f.guard(cls.trial)

    def test_guard_composition(self):
        self.assertEqual(f.r.sha(self.trial),f.SHA)
        self.assertEqual(f.apply(f.guard(self.base)),self.guarded)
        self.assertEqual(f.r.sha(self.guarded),'6dbeac0965df3f5fd9e25af923302f064321e88f80b9ae163a023e8e65dbb62f')
        for pc in (f.SRC,f.CODE,f.BRANCH,f.TABLE,f.ART,f.CHOICES,0x3d5740):
            damaged=bytearray(self.base)
            damaged[pc]^=1
            with self.assertRaises(ValueError):
                f.apply(bytes(damaged))
        for pc in (f.HIT,f.GUARD):
            damaged=bytearray(self.trial)
            damaged[pc]^=1
            with self.assertRaises(ValueError):
                f.guard(bytes(damaged))
        with self.assertRaises(ValueError):
            f.guard(self.guarded)

    def test_every_14px_slice(self):
        table,art,options=f.graphics()
        i=0
        for name,n,pc,raw in f.records():
            expected=f.lettering(name,n)
            points=set()
            k=0
            for j in range(n):
                k+=1+(raw[k]<0x24)
                index=2*((pc+k)&255)
                offsets=options if n==6 else table
                self.assertEqual(int.from_bytes(offsets[index:index+2],'little'),0xca00+f.menu.glyph(i))
                for x in range(16):
                    for y in range(16):
                        if art[f.menu.glyph(i)+y//8*128+y%8+x//8*8]&(128>>(x%8)):
                            self.assertLess(x,14)
                            self.assertLess(y,14)
                            points.add((j*14+x,y+1))
                i+=1
            self.assertEqual(expected,points)
        self.assertEqual(i,27)

    def test_allowances(self):
        # Derive tick costs from the actual slow-ROM loop and padding.
        for n in (202,212,258,278,282,324,422-46):
            raw=f.delay(n)
            self.assertEqual(raw[:1]+raw[2:6],bytes.fromhex('a200cad0fd'))
            clocks=18+raw[1]*36
            remaining=raw[6:]
            while remaining:
                op,delta={0x80:(2,22),0x89:(3,24),0xea:(1,14)}[remaining[0]]
                clocks+=delta
                remaining=remaining[op:]
            self.assertEqual(n,clocks)
        self.assertEqual(32+14+48+24+24+16+152+282+56,648)
        self.assertEqual(32+14+48+24+24+22+116+166+202,648)

    @unittest.skipUnless((f.ROOT/'guarded/index.html').is_file(),'Guarded cold recordings')
    def test_guarded_campaign(self):
        result=f.verify(f.ROOT/'guarded',f.guard(self.base),self.guarded)
        self.assertEqual((result['frames'],result['battle'],result['tiles'],result['menus']),
                         (49130,19700,2309,4))
        for name in ('battle.tsv','trace.tsv','formation.z'):
            self.assertEqual((f.ROOT/'guarded/trial'/name).read_bytes(),
                             (f.ROOT/'final/trial'/name).read_bytes())

    @unittest.skipUnless((f.ROOT/'orders/restored/formation.z').is_file(),'Cold strategy tests')
    def test_live_strategy_guard(self):
        data=f.check_cases(f.ROOT/'orders')
        self.assertEqual(data['restored'],['one-b','two-b','victory'])
        self.assertEqual(data['identical'],27)
