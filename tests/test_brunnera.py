"""Regression and visual evidence for the Goblin, Kamaitachi and Firespit encounters."""
import json
import unittest

from tools import brunnera_check as q

b,u=q.b,q.u


class Brunnera(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.parent.read()
        cls.trial=b.apply(cls.base)

    def test_recipe(self):
        self.assertEqual(q.r.sha(self.base),'4acd8f5fea01e961a39a1065e75448098dfcc53181772efd6a14f16f6bc0164a')
        self.assertEqual(q.r.sha(self.trial),u.SHA)
        pieces=b.edits(self.base)
        self.assertEqual((len(pieces),sum(len(raw)for _,raw in pieces)),(32,2241))
        self.assertTrue(all(a+len(raw)<=z for (a,raw),(z,_)in zip(pieces,pieces[1:])))
        self.assertEqual(self.base[0x3d0000:0x3e0000],self.trial[0x3d0000:0x3e0000])
        self.assertEqual(self.base[0x410000:0x413c00],self.trial[0x410000:0x413c00])
        self.assertEqual(self.base[0x2d61b0:0x2d6201],self.trial[0x2d61b0:0x2d6201])

    def test_reject_collisions(self):
        for address in (0x5ecb7c,0x5ed358,0x6e1201,0x2d6220,0x5e64e0,0x5eb337,
                        0x618d69,0x3d3864,0x3d1180,0x3d38be,0x2e1500):
            cart=bytearray(self.base)
            cart[address]^=1
            with self.subTest(site=hex(address)),self.assertRaises(ValueError):
                b.validate(bytes(cart))
        for address,payload in ((0x410000,'00186e2018'),(0x7f1000,'2232186e'),(0x7f1000,'5c00d35e')):
            cart=bytearray(self.base)
            data=b.h(payload)
            cart[address:address+len(data)]=data
            with self.assertRaises(ValueError):
                b.validate(bytes(cart))

    def test_branches(self):
        def relative(site):
            return site+2+int.from_bytes(self.trial[site+1:site+2],'little',signed=True)
        for site in (0x25,0x36,0x45,0x4f,0x59,0x63,0x6f,0x76,0x80):
            self.assertEqual(relative(0x5eb300+site),0x5eb31b)
        for site,target in ((0x5ecb11,0x5ecb7c),(0x5ecb16,0x5ecb95),
                            (0x5e6bc9,0x5e6c16),(0x618d84,0x618dcb),(0x618d86,0x618d6a),
                            (0x5ed334,0x5ed360)):
            self.assertEqual(relative(site),target)
        self.assertEqual(self.trial[0x5ed351:0x5ed359],b.h('28 ea8900 5cdcaafe'))
        self.assertEqual(self.trial[0x5e6c16:0x5e6c19],b.h('4c99cb'))
        self.assertEqual(self.trial[0x6e1580:0x6e1589],b.h('08e664c23048da5a8b'))

    def test_fixture_clocks(self):
        self.assertEqual([len(u.cases(flag))for flag in (True,False)],[30,74])
        for group,first,flag in (('upper',3,True),('names',18,False)):
            prior=u.prior(flag)
            self.assertEqual(q.CLOCKS[group][first:first+len(prior)],(0,)*len(prior))
        self.assertEqual(u.cases(True)[-1][1:4],(0x3738,0xfd,0x15b5))
        self.assertEqual(q.CLOCKS['upper'][-1],0)
        self.assertEqual([len(b.mask(i))for i in range(5)],[320,192,288,480,448])

    def test_rejected_late_only_route(self):
        rejected=b.ROOT/'fix1'
        self.assertEqual((rejected/'sha256.txt').read_text().strip(),
                         '21745b9b93338477c50529ef84ff21ea9ea0fee20282d81800befbf662e544e9')
        a,z=[(folder/'field.tsv').read_bytes().splitlines()[:40501]for folder in (u.ROOT/'control/cold',rejected)]
        self.assertEqual(next(i for i,(x,y)in enumerate(zip(a,z))if x!=y),38976)
        self.assertEqual(next(i for i,(x,y)in enumerate(zip(a,z))if x.split()[:13]!=y.split()[:13]),40479)
        self.assertNotEqual(a[40500].split()[9],z[40500].split()[9])
        with self.assertRaisesRegex(ValueError,'Gameplay changed at 40479'):
            q.fields(a,z)

    def test_recordings(self):
        result=q.verify(u.ROOT,self.base,self.trial)
        self.assertEqual(result,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(u.ROOT),(u.ROOT/'index.html').read_text())
        self.assertEqual((u.ROOT/'control/cold/field.tsv').read_bytes(),
                         (b.parent.FINAL/'battle/trial/cold/field.tsv').read_bytes())
        self.assertEqual(result['field'],dict(frames=169771,cpu=9,changed=1436,early=600))
        clips=result['battle'].values()
        self.assertEqual([sum(t[k]for t in clips)for k in ('frames','visible','cpu')],[21488,844,324])
        self.assertEqual((len(q.TURNS),len(q.SHOTS)),(35,31))
        self.assertEqual(q.gallery(u.ROOT).count('<figure>'),62)
        self.assertEqual(sum(t['earlier']for t in result['assisted'].values()),57)
        self.assertEqual(sum(t['accepted']for t in result['assisted'].values()),21)
