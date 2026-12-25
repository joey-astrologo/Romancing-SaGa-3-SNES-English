"""Separate Steam source usage from script visits on the two test cartridges."""
from tools import story_map as sm, rowan_build, hawthorn as h
import json
import unittest


class StoryMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=sm.script_progress.translated(rowan_build.build())

    def test_unique_sources(self):
        lines=sm.ledger(self.base)
        self.assertEqual(len(lines),241)
        self.assertEqual(lines[60829],(0x850,0x851))
        self.assertTrue({60552,60568,60591}<=lines.keys())
        self.assertFalse({59701,60257,60555,60572,60596,62191,62067}&lines.keys())
        self.assertEqual(set(sm.ledger(self.base,True))-set(lines),{62231,62248,62273})

    def test_no_double_assignment(self):
        base=dict(self.base)
        base[61709],base[61876]=base[61876],base[61709]
        with self.assertRaisesRegex(ValueError,'Conflicting scene'):
            sm.ledger(base)

    def test_openings(self):
        for k,d,sha,counts in [('laurel',sm.laurel.ROOT/'clean',sm.laurel.SHA,(241,66,64,27)),
                               ('hawthorn',h.ROOT/'actor',h.SHA,(244,67,66,29))]:
            report=sm.assemble(d,sm.ROOT/'extra'/k,sha,self.base,throne=k=='hawthorn')
            self.assertEqual(report,json.loads((sm.ROOT/k/'records.json').read_text()))
            self.assertEqual(tuple(report['stats'][key]for key in ('records','scripts','observed','both')),counts)
            self.assertEqual(set(report['stats']['routes']),set(sm.r.ROUTES))
            rows=report['events']
            self.assertEqual(len(rows),3072)
            self.assertFalse(rows[0]['seen'])
            self.assertFalse(rows[0x85d]['translated'])
            self.assertIn('khalid',rows[0x85d]['seen'])
            self.assertEqual(set(rows[0x858]['seen']),{'khalid','mikhail'})
            self.assertEqual(set(rows[0x40d]['seen']),{'katarina'})
            self.assertEqual(bool(rows[0x861]['seen']),k=='hawthorn')

    def test_mixed_traces_rejected(self):
        d=sm.laurel.ROOT/'clean'
        with self.assertRaisesRegex(ValueError,'Mixed route'):
            sm.visits(d,sm.ROOT/'extra/hawthorn',sm.laurel.SHA,sm.spans(d,sm.laurel.SHA))

    def test_audience(self):
        from tools import sycamore as s
        d=s.ROOT/'guard'
        report=sm.assemble(d,d/'extra',s.PUNCT,self.base,throne=True,audience=True)
        self.assertEqual(report,json.loads((sm.ROOT/'sycamore/records.json').read_text()))
        self.assertEqual(tuple(report['stats'][key]for key in ('records','scripts','observed','both')),(254,67,68,29))
        rows=report['events'][0xb59]['translated']
        self.assertEqual([row[0]for row in rows],[71547,71558,71562,71566,71570,71575,71589,71593,71598,71612,71620])
        self.assertIn('khalid',report['events'][0xb59]['seen'])
        with self.assertRaisesRegex(ValueError,'Missing Thomas'):
            sm.ledger(self.base,audience=True)
