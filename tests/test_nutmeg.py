import json
from unittest import TestCase
from tools import nutmeg_preview as preview

suite=preview.suite
n,root=suite.n,suite.ROOT


class NutmegCase(TestCase):
    def test_build(self):
        images=n.images()
        self.assertEqual({k:n.r.sha(v) for k,v in images.items()},n.DIGESTS)
        self.assertEqual(preview.TARGET.read_bytes(),images['test'])
        self.assertTrue(all(v==n.read(k) for k,v in images.items()))

    def test_ledger(self):
        data=json.loads((n.r.WORK/'story-map/nutmeg/records.json').read_text())
        self.assertEqual(data['sha256'],n.SHA)
        self.assertEqual(len(n.ledger()),10)
        info=n.scenes(n.s.redwood.h.myules.first.SOURCE.read_bytes())
        self.assertEqual(len(info['events']),51)
        self.assertEqual(len(set(info['bits'])),2765)
        for record,key in n.ledger().items():
            item=data['events'][key]
            self.assertIn(record,[x[0] for x in item['translated']])
            self.assertEqual((int(item['start'],16),int(item['limit'],16)),info['events'][key])
        for key in (0x86c,0x87e,0x52e):
            self.assertNotIn('katarina',data['events'][key]['seen'])

    def test_quest(self):
        v=suite.towns()
        self.assertEqual(v['journey']['release'],35571)
        self.assertEqual(v['journey']['flags'],[0,64,65,66,67])
        self.assertEqual(v['rooms']['cases']['gift']['wp'],[1,26])
        self.assertEqual(v['rooms']['cases']['gift']['money'],[2100,2100])
        self.assertEqual(v['clues']['results']['nohint']['inn'],'882')
        self.assertEqual(v['clues']['results']['clue']['inn'],'86C')

    def test_fights(self):
        v=suite.fights_check()
        self.assertEqual(v['boss']['video']['visible'],68)
        self.assertEqual(sum(len(c['scratch']) for c in v['camp']),5)
        self.assertEqual(sum(c['observations'] for c in v['camp']),214590)
        phases=suite.timing()
        self.assertEqual(sum(v['changes'] for v in phases.values()),36)
        self.assertEqual(max(v['peak'] for v in phases.values()),16)

    def test_menus(self):
        data=n.read()
        settings=n.settings.verify(root/'menu',n.read('no-menu'),data)
        self.assertEqual(sum(v['snapshots'] for v in settings.values()),138)
        self.assertEqual(sum(v['changed_beam_clocks'] for v in settings.values()),18)
        result=n.settings.forms.verify(root/'formation',data,repeat_n3=root/'repeat/n3/trial')
        self.assertTrue(result['corrected'])
        self.assertEqual(result['formations']['n3']['states'],2471)

    def test_guards(self):
        v=json.loads((root/'results.json').read_text())
        preview.validate(v)
        with self.assertRaisesRegex(ValueError,'Unexpected Nutmeg'):
            preview.stage(n.read('no-rooms'),v)
        for mutation in (dict(sha256=n.c.REPAIR),dict(sources=dict(v['sources'],both=64)),
                         dict(timing={}),dict(settings={}),dict(town=dict(v['town'],journey={}))):
            with self.assertRaises(ValueError):
                preview.validate(dict(v,**mutation))
