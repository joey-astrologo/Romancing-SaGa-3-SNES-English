import json
from unittest import TestCase
from tools import sequoia as s, sequoia_preview as preview


class SequoiaCase(TestCase):
    def test_build_and_control(self):
        image=s.checked()
        self.assertEqual(preview.TARGET.read_bytes(),image)
        original=s.minus_skills(image)
        self.assertNotEqual(original,image)
        with self.assertRaisesRegex(ValueError,'Skills bytes'):
            s.minus_skills(original)
        self.assertEqual(s.r.sha(s.pair()[1]),s.SHA)

    def test_regions_and_sources(self):
        info=s.scenes(s.redwood.h.myules.first.SOURCE.read_bytes())
        self.assertEqual(len(info['events']),42)
        self.assertEqual(len(set(info['bits'])),2540)
        ledger=s.ledger()
        self.assertEqual(set(ledger.values()),{0x4f6,0x8cd,0x51e,0x882,0x884})
        self.assertEqual(ledger[41080],0x882)
        self.assertNotIn(63644,ledger)

    def test_town(self):
        town=s.town_checks()
        self.assertEqual(town['aligned'],1116)
        self.assertEqual(sum(town['frames'].values()),130493)
        self.assertEqual(town['routing']['samples'],229379)

    def test_skills_and_pages(self):
        image=(s.FINAL/'test.sfc').read_bytes()
        self.assertEqual(set(s.panels(s.FINAL,image)),{'skills','spells','wide'})
        result=s.menus(s.FINAL,image)
        self.assertEqual(result['skills']['six']['frames'],1481)
        self.assertEqual(result['formation']['normal']['selected'],'Free For All')

    def test_gate(self):
        data=json.loads((s.FINAL/'results.json').read_text())
        preview.validate(data)
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            preview.validate(dict(data,sha256=s.SHA))
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            preview.validate(dict(data,town=dict(data['town'],aligned=1115)))
        with self.assertRaisesRegex(ValueError,'Unexpected Sequoia'):
            preview.stage(s.actions.CART.read_bytes(),data)
