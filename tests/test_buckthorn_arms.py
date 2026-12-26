"""Protect both ordinary Julian rows, B restoration and the earlier readers."""
import json
import unittest
from tools import buckthorn_arms_check as c

m,t=c.m,c.t
h=m.h


class BuckthornArms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.parent()
        cls.trial=m.apply(cls.base)

    def test_standalone(self):
        self.assertEqual(t.apply(t.b.parent.read()),self.base)
        self.assertEqual(m.r.sha(self.trial),m.SHA)
        self.assertEqual((m.FINAL/'test.sfc').read_bytes(),self.trial)
        m.free(m.r.rom_bytes())
        with self.assertRaises(ValueError):
            m.apply(self.trial)

    def test_lists_and_storage(self):
        for address in (0x686c4c,0x3d980e,0x3d2da6,0x2a0800,0x2d7180,0x6ac729):
            changed=bytearray(self.base)
            changed[address]^=1
            with self.assertRaises(ValueError):
                m.apply(bytes(changed))
        changed=bytearray(self.base)
        changed[0x7f4000:0x7f4003]=(0x6ecaa4+170).to_bytes(3,'little')
        with self.assertRaisesRegex(ValueError,'Pointer'):
            m.apply(bytes(changed))

    def test_branch_targets(self):
        self.assertEqual(self.trial[0x68c70d:0x68c70f],h('d02f'))
        self.assertEqual(0x68c70f+self.trial[0x68c70e],0x68c73e)
        self.assertEqual(self.trial[0x68c73e:0x68c740],h('8056'))
        self.assertEqual(0x68c740+self.trial[0x68c73f],0x68c796)
        self.assertEqual(self.trial[0x68c740:0x68c78e],self.base[0x68c740:0x68c78e])
        for pc in (0x6ac76e,0x6ae8d4):
            self.assertEqual(self.trial[pc:pc+3],h('cad0fd'))
        self.assertIn(h('a9028565248aeaa5ac'),self.trial[0x6ac768:0x6ac7ba])
        self.assertNotIn(h('e68a'),self.trial[0x6ac768:0x6ac7ba])
        with self.assertRaisesRegex(ValueError,'overflow'):
            m.block('80@far','ea'*128,'.far')

    def test_pixel_protection(self):
        paths=[m.FINAL/side/'entry'for side in c.u.SIDES]
        streams=[c.q.c.c.STREAM(path/'screens.z',114688,range(c.run.ENTRY+1,c.u.CUT))for path in paths]
        for (tick,a),(_,z)in zip(*streams):
            if tick==145699:
                visible=c.region('entry',tick)
                c.pixels(a,z,visible)
                for x,y in ((33,32),(86,52),(96,57),(13,35)):
                    changed=bytearray(z)
                    changed[y*512+x*2]^=1
                    with self.assertRaises(ValueError):
                        c.pixels(a,bytes(changed),visible)
                return
        self.fail('Missing natural list')

    def test_release_evidence(self):
        report=c.verify(m.FINAL,self.base,self.trial,prior=m.ROOT/'twelve')
        self.assertEqual((report['frames'],report['changed']),(4615,1256))
        self.assertEqual(sum(branch['samples']for branch in report['branches'].values()),218)
        self.assertEqual([p['active']for p in report['probes'].values()],[4,5])
        self.assertEqual(len(report['prior']['palace']),11)
        self.assertEqual(report['prior']['thomas'],137415)
        self.assertEqual(report['prior']['later'],[66609,60])
        self.assertEqual(json.loads((m.FINAL/'results.json').read_text()),report)
        self.assertEqual((m.FINAL/'index.html').read_text(),c.render(m.FINAL,report))
