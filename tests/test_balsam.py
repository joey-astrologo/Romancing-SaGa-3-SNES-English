"""Purslane weapon overlay, controller evidence and masked draw requests."""
import json
import unittest

from tools import balsam_rail as b, balsam_check as c, balsam_run as u


class Balsam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.parent.read()
        cls.trial=b.aligned(cls.base)

    def test_exact_image(self):
        b.free(b.r.rom_bytes())
        self.assertEqual(b.r.sha(self.trial),b.ALIGNED_SHA)
        self.assertEqual(self.trial,(b.ALIGNED/'test.sfc').read_bytes())
        self.assertEqual(b.r.sha(b.apply(self.base)),b.SHA)
        guards=[(addr,len(data))for addr,data in b.aligned_edits(self.base)]
        self.assertEqual(guards,[(0x2d7180,53),(0x68711f,3),(0x689b70,14),(0x689b80,73),
                                 (0x68c2a8,4),(0x68c700,62),(0x68c740,78),(0x6d4780,224),(0x6e7410,224)])
        self.assertEqual(self.trial[0x2d719c:0x2d71b5],self.base[0x2a0f66:0x2a0f7f])

    def test_reject_occupied_or_referenced(self):
        for pc,size in b.AREAS:
            touched=bytearray(self.base)
            touched[0x7d5000:0x7d5003]=(pc+size-1).to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Pointer'):
                b.free(bytes(touched))
            used=bytearray(self.base)
            used[pc%4194304 if pc>>16==0xed else pc]^=1
            with self.assertRaises(ValueError):
                b.free(bytes(used))
        event=bytearray(self.base)
        event[0x410000:0x410005]=b.h('7071ed9071')
        with self.assertRaisesRegex(ValueError,'event'):
            b.free(bytes(event))

    def test_guards(self):
        for addr in (0x68711f,0x68c2a8,0x2a0f66,0x3d02c8,0x6870c8):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                b.aligned(bytes(bad))

    def test_destinations(self):
        cart=self.trial
        for pc,addr in ((0x2d7180,0x2d719c),(0x2d7187,0x2d7198),(0x2d718e,0x2d7194),
                        (0x689b75,0x689b7b),*((0x68c700+n,0x68c735)for n in (6,13,20,27,33,39,45))):
            self.assertIn(cart[pc],(0xd0,0xf0))
            self.assertEqual(pc+2+int.from_bytes(cart[pc+1:pc+2],'little',signed=True),addr,hex(pc))
        self.assertEqual(cart[0x68711f:0x687122],b.h('4c00c7'))
        self.assertEqual(cart[0x68c2a8:0x68c2ac],b.h('5c8071ed'))
        self.assertEqual(cart[0x68c735:0x68c73e],b.h('c220fa68285cdaaafe'))

    def test_prior_bosses(self):
        results=c.palace(b.ALIGNED,self.trial)
        self.assertEqual((len(results),results['khalid'],results['narcissus/third'],results['long']),
                         (11,24851,2827,5827))

    def test_timing_counterexample(self):
        for key,t in [('steady',145977),('quick',145845)]:
            def cpu(root):
                return [(root/side/key/f's{t}.bin').read_bytes()[:119]for side in u.SIDES]
            a,z=cpu(b.FINAL)
            self.assertNotEqual(a,z)
            self.assertEqual(cpu(b.ALIGNED),[a,a])

    def test_review(self):
        root=b.ALIGNED
        report=c.verify(root,self.base,self.trial,earlier=True)
        self.assertEqual((report['video'],report['changed']),(1643,461))
        self.assertEqual(report,json.loads((root/'results.json').read_bytes()))
        self.assertEqual(c.render(root,report),(root/'index.html').read_text())
        for key,total in [('initial',69),('restore',90)]:
            result=report['probes'][key]
            self.assertEqual((result['requests'],result['translated']),(total,4))
            self.assertTrue({'moulin','rouge','broadpalace'}.isdisjoint(result['clock_shifts']))
