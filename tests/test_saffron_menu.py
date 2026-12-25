"""Unsigned Equipment numbers and restoration, including single-row shields."""
import unittest
from tools import saffron_menu as t

ROOT=t.ROOT/'checked'


@unittest.skipUnless((t.anise.ROOT/'no-roster.sfc').exists(),'Private Anise controls')
class Equipment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.base()
        cls.trial=t.apply(cls.base)

    def test_local_scope(self):
        self.assertEqual(t.r.sha(self.trial),t.SHA)
        for i,j in [(0x56714,0x56970),(0x5cba8,0x5cc4d),(0x2dbfc0,0x2dc040),(0x5dd000,0x5de000)]:
            self.assertEqual(self.base[i:j],self.trial[i:j])
        for p,data in t.edits(self.base):
            self.assertTrue(0x5591a<=p<=0x56edf or t.START<=p<p+len(data)<=t.START+0xcc0 or p==0x5e0029)
            self.assertEqual(data,self.trial[p:p+len(data)])
        self.assertEqual(self.trial[0x56d27:0x56d2c],self.trial[0x56d92:0x56d97])
        self.assertEqual(t.sources()[95],'Wondrous Bangle')

    def test_collision_guards(self):
        for p in [t.START,t.START+0xcbf,0x56d27,0x568f4,0x55ad4,0x52e7f,0x5cba8,0x5e0029]:
            with self.subTest(p=hex(p)),self.assertRaises(ValueError):
                tampered=bytearray(self.base)
                tampered[p]^=1
                t.edits(bytes(tampered))
        with self.assertRaisesRegex(ValueError,'direct'):
            t.edits(bytes.fromhex('5c00d065')+self.base[4:])
        with self.assertRaisesRegex(ValueError,'occupied'):
            t.apply(self.trial)

    def test_full_decimal_range(self):
        data=bytearray(65536)
        data[0x4320:0x47e0]=t.gear.restore(self.base)
        for n in range(100):
            a,b=divmod(n,10)
            for i,val in enumerate((2+4*a if a else 0,2+4*b)):
                j=0xad90+2*i
                data[j:j+2]=bytes((val,32))
                data[j+64:j+66]=bytes((val+2 if val else 0,32))
            actual,changes=t.video(bytes(data),self.base)
            mask=set()
            for (x,y),(_,tile)in changes.items():
                mask.update(t.gear._mask(actual,x,y,tile))
            cell=bytes(data[0xad90:0xad94]+data[0xadd0:0xadd4])
            self.assertEqual(mask,{(128+x,350+y)for x,y in t.gear.ash_digits.pixels(self.base,cell)})

    @unittest.skipUnless((ROOT/'checks.json').exists(),'Local paired Equipment and store recordings')
    def test_exit_and_shop_proofs(self):
        result=t.verify(ROOT,self.base,self.trial)
        runs=result['equipment']
        for k,n in dict(states=12547,waits=11021,video=1086,party=502,transfers=20).items():
            self.assertEqual(sum(x[k]for x in runs.values()),n)
        self.assertEqual(sum(len(x['poses'])for x in runs.values()),101)
        self.assertEqual(runs['shoulder']['blank'],[253]*9+[240])
        for m in t.SHIELDS:
            for f in [8794,8880,9150,9420]:
                a,b=[(ROOT/m/d/f'{f}.vram').read_bytes()for d in ('control','trial')]
                self.assertEqual(a,b)
        shops=result['shop']
        self.assertEqual(sum(s['formatter']for s in shops.values()),1368)
        self.assertEqual(sum(len(s['screens'])for s in shops.values()),93)
        self.assertEqual(sum(s['uploads']for s in shops.values()),663)


COMBINED=t.r.WORK/'saffron/timed/A'


@unittest.skipUnless((ROOT/'checks.json').exists() and (COMBINED/'equipment/checks.json').exists(),
                     'Combined timed A comparison')
class Timed(unittest.TestCase):
    def test_combined_traces(self):
        # The battle and dialogue overlay should not be on any of the
        # exercised menu paths. Compare both control and replacement.
        base,trial=[(COMBINED/file).read_bytes()for file in ('no_menu.sfc','test.sfc')]
        self.assertEqual(t.r.sha(base),'857b9e1e23c23ac7177e52c29d04236212ef724470a17d0ef8097bf7ab135a9d')
        self.assertEqual(t.r.sha(trial),'20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af')
        joined=COMBINED/'equipment'
        recorded=t.verify(joined,base,trial)
        self.assertEqual(recorded['equipment']['shoulder']['selector_ppu'],25)
        self.assertEqual(recorded['equipment']['shoulder']['poses'][9150],(9150,9150))
        for route in (*t.ROUTES,*(f'shop/{m}' for m in t.shop.ROUTES)):
            keys=['trace.tsv'] if route.startswith('shop/') else ['trace.tsv','beam.tsv']
            for side in ['control','trial']:
                for key in keys:
                    with self.subTest(route=route,side=side,key=key):
                        expected=(ROOT/route/side/key).read_bytes()
                        recorded=(joined/route/side/key).read_bytes()
                        self.assertEqual(t.r.sha(expected),t.r.sha(recorded))
