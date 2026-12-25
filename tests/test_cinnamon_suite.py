import json
from unittest import TestCase
from tools import cinnamon_preview as preview

suite=preview.suite


class CinnamonCartridge(TestCase):
    def test_private_trial(self):
        v=json.loads((suite.ROOT/'suite.json').read_text())
        preview.validate(v)
        self.assertEqual(preview.TARGET.read_bytes(),suite.image())
        with self.assertRaisesRegex(ValueError,'Unexpected Cinnamon'):
            preview.stage((suite.ROOT/'no-bird.sfc').read_bytes(),v)
        for bad in [dict(sources=dict(v['sources'],records=347)),dict(formation=dict(v['formation'],corrected=False)),
                    dict(battle=dict(v['battle'],canopy=dict(v['battle']['canopy'],samples=26)))]:
            with self.assertRaisesRegex(ValueError,'Incomplete Cinnamon'):
                preview.validate(dict(v,**bad))

    def test_tracker(self):
        data=json.loads((suite.r.WORK/'story-map/cinnamon/records.json').read_text())
        self.assertEqual(data['sha256'],suite.SHA)
        self.assertEqual(data['stats'],json.loads((suite.ROOT/'suite.json').read_text())['sources'])
        info=suite.scenes(suite.s.redwood.h.myules.first.SOURCE.read_bytes())
        self.assertEqual(len(info['events']),44)
        self.assertEqual(len(set(info['bits'])),2577)
        for event,line in [(0x534,65715),(0x538,65747)]:
            item=data['events'][event]
            self.assertEqual([x[0] for x in item['translated']],[line])
            self.assertIn('katarina',item['seen'])
            self.assertEqual((int(item['start'],16),int(item['limit'],16)),info['events'][event])

    def test_canopy(self):
        result=suite.canopy(suite.ROOT,(suite.ROOT/'no-bird.sfc').read_bytes(),suite.image())
        self.assertEqual((result['runs'],result['samples']),(6,27))
