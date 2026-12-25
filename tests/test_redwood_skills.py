"""Paired replay on the combined recruitment, ferry, names and Kick candidate."""
from unittest import TestCase
from tools import redwood_skills as s


class RedwoodSkills(TestCase):
    def test_isolated_overlay(self):
        reference=s.skill.source()
        with self.assertRaises(ValueError):
            s.apply(reference)
        parent=(s.redwood.ROOT/'test.sfc').read_bytes()
        trial=s.apply(parent)
        self.assertEqual(trial,(s.ROOT/'test.sfc').read_bytes())
        self.assertEqual(s.r.sha(trial),s.SHA)
        with self.assertRaises(ValueError):
            s.apply(trial)
        self.assertEqual(trial[0x5d8000:0x5da200],parent[0x5d8000:0x5da200])

    def test_complete_routes(self):
        report=s.verify()
        self.assertEqual(report['parent'],s.redwood.SHA)
        self.assertEqual(report['sha256'],s.SHA)
        for case,dmas in [('equipment',784),('direct',1174)]:
            result=report[case]
            self.assertEqual(result['original_dma'],dmas)
            self.assertEqual(result['rows'],10)
            self.assertEqual(result['states'],2681)
            self.assertEqual(result['frames'],46)
            self.assertEqual(result['unblank'],[244,255])
        self.assertEqual(report['six']['bytes'],8583876)
