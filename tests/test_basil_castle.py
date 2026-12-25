from unittest import TestCase
from tools import basil_castle as c, basil_checks as suite


class CastleCase(TestCase):
    def test_native_and_steam(self):
        base=c.parent()
        self.assertEqual(c.r.sha(c.timed()),c.SHA)
        changes=c.event(base)
        self.assertEqual(len(changes['marks']),36)
        self.assertEqual(changes['events'],{0x4df:(0x533480,0x53351f),0x4e0:(0x533520,0x533552)})
        self.assertEqual(changes['edits'][2][1][:33],base[0x3b4f92:0x3b4fb3])
        for event in (0x4df,0x4e0,0x4e1,0x4e2,0x4e9):
            lo,hi,_=c.INTRO if event==0x4e0 else c.t.SCRIPTS[event]
            self.assertEqual(base[lo:hi],c.r.rom_bytes()[lo:hi])

    def test_changed_source(self):
        base=c.parent()
        for pos in (0x3b4fa0,0x3b4fc3,c.START,0x540690,c.CODE,c.HOOK,0x3d1e2e,0x3d14c0,
                    c.road.g.f.TABLE+5*0x4df,c.road.g.f.TABLE+5*0x4e0):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                bad=bytearray(base)
                bad[pos]^=1
                c.event(bytes(bad))

    def test_branches(self):
        self.assertEqual(c.branches(c.TIMED,c.SHA),dict.fromkeys(('4DF','4E0','4E1','4E2'),524))
        with self.assertRaises(ValueError):
            c.branches(c.TIMED,c.q.DIGESTS['A'])

    def test_controller(self):
        report=suite.journey(c.TIMED,combined=False)
        self.assertEqual(report['buttons'],[])
        self.assertEqual(report['stills'],41)
        self.assertEqual(report['money'][-1][1],2620)
        self.assertEqual(len(report['wins']),13)
