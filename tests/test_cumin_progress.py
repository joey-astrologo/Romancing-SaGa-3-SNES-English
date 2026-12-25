import json
import unittest
from tools import cumin_progress as report,cumin as c,story_map,rowan_build


class CuminCoverage(unittest.TestCase):
    def test_ledger(self):
        base=story_map.script_progress.translated(rowan_build.build())
        old=story_map.ledger(base,True,'sorrel')
        current=story_map.ledger(base,True,'cumin')
        self.assertEqual({k:v for k,v in current.items()if k not in old},
                         {50639:(0x491,),50459:(0x48c,),50472:(0x48c,),
                          65659:(0x532,),65686:(0x532,),65700:(0x533,)})
        self.assertEqual({k:current[k] for k in old},old)
        root=c.FINAL
        data=story_map.assemble(root,root/'extra',c.SHA,base,throne=True,audience='cumin',palace=root/'palace')
        self.assertEqual(data,json.loads((report.TRACKER/'records.json').read_text()))
        self.assertEqual(report.counts('cumin')[0],(484,165,96,158))
        self.assertEqual(data['events'][0x532]['seen'],{'katarina':28185,'thomas':125650})
        self.assertEqual(data['events'][0x533]['seen'],{'katarina':28602})
        self.assertEqual(data['events'][0x491]['seen'],{'khalid':79469})

    def test_visited_scripts(self):
        data=json.loads((report.TRACKER/'records.json').read_text())
        rows=report.audit(data)
        self.assertEqual(rows,json.loads((report.TRACKER/'audit.json').read_text()))
        self.assertEqual(len(rows),62)
        self.assertEqual([r['event']for r in rows if r['glyphs']],['85D','BE0'])
        data['events'][0x491]['seen']={}
        with self.assertRaisesRegex(ValueError,'Unexplained route change'):
            report.audit(data)

    def test_report(self):
        page=report.render()
        self.assertEqual(page,(c.ROOT/'progress.html').read_text())
        self.assertIn('../caraway-commands/joined/index.html',page)
        self.assertIn('../mint/final/index.html',page)
        self.assertIn('112 menu appearances',page)
        self.assertIn('541,143 frames',page)
        self.assertIn('96 of 158',page)
        self.assertIn('91 of 154',page)
        self.assertIn('35–40%',page)
        self.assertIn('../pepper-walk/paired/index.html',page)
        self.assertIn('511 records across 177 scripts',page)
        self.assertIn('../pepper/paired/index.html',page)
        self.assertIn('500 records across 174 scripts',page)
        self.assertIn('../carob/paired/index.html',page)
        self.assertIn('495 records across 172 scripts',page)
        self.assertIn('../cumin-travel/final/index.html',page)
