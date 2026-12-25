"""Independent guard, cartridge and replay proof for the Ellen follow-on."""
from unittest import TestCase,skipUnless
from tools import fennel_knee as k


class FennelKnee(TestCase):
    def test_extra_branches(self):
        parts=dict(k.program())
        self.assertEqual(0xee3a+parts[0x5eee39][0],0xee6f)
        code=parts[0x5eee6f]
        self.assertEqual(code[:3],k.h('c910d0'))
        self.assertEqual(code[4:12],k.h('c220a580c90700d0'))
        for i in (3,12):
            self.assertEqual(0xee6f+i+1+int.from_bytes(code[i:i+1],'little',signed=True),0xee67)
        self.assertEqual(code[13:],k.h('4c08f8'))
        self.assertEqual(parts[0x5ef808],k.h('a96ff84ce0f7'))
        self.assertEqual(len(parts[0x60d008]),448)
        self.assertLessEqual(len(parts[0x5ef870]),0x90)
        self.assertEqual(parts[0x5ef870][-7:],k.h('d0fdab7a4c40f8'))

    def test_reward_spacing(self):
        points,_=k.m.rewards.latin.compose('Knee Split!',k.m.rewards.batch.FONT)
        right=max(x for x,y in points)
        self.assertEqual(right-max(x for x,y in points if x<right-1),3)
        self.assertLess(right,111)

    @skipUnless((k.f.FINAL/'test.sfc').is_file(),'private Fennel required')
    def test_overlay(self):
        parent=k.f.read()
        trial=k.apply(parent)
        self.assertEqual(k.r.sha(trial),k.SHA)
        self.assertEqual(parent[0x5eee80:0x5ef800],trial[0x5eee80:0x5ef800])
        self.assertEqual(parent[0x5ef840:0x5ef870],trial[0x5ef840:0x5ef870])
        with self.assertRaises(ValueError):
            k.edits(trial)

    @skipUnless((k.ROOT/'index.html').is_file(),'private Knee Split proof required')
    def test_openings(self):
        parent=k.f.read()
        report=k.verify(k.ROOT,parent,k.apply(parent))
        self.assertEqual([report[name]['previous'] for name in k.NAMES],[29323,29684])
        self.assertEqual(sum(row['records']for row in report.values()),71080)
        self.assertEqual([report[name]['video']for name in k.NAMES],
            ['01170ae2b186a9e003e038d0bdf89205c8523d8de95d50d290bbb5e283c9257a',
             'a457d2b6008c5becc3559412e7b065c2b5dc0dd6dd354ef0549ae1c19343e558'])
        self.assertEqual((k.ROOT/'index.html').read_text().count('data:image/png;base64,'),4)
