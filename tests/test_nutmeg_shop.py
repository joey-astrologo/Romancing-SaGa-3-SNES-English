from unittest import TestCase
from tools import nutmeg_shop as t


class NutmegShop(TestCase):
    def test_composition(self):
        base,no_settings,trial=t.images()
        self.assertEqual([t.r.sha(x) for x in (base,no_settings,trial)],
                         [t.nutmeg.SHA,t.NO_SETTINGS,t.SHA])
        self.assertEqual(t.shop.edits(t.settings.source()),t.shop.edits(base))
        self.assertTrue(t.settings.forms.corrected(trial))

    def test_live_shop_and_settings(self):
        report=t.verify()
        for name,entries in (
                ('settings',dict(states=8043,labels=161,snapshots=138,redraws=23)),
                ('shop',dict(states=10983,scenes=93,fields=60,uploads=37))):
            for key,value in entries.items():
                self.assertEqual(sum(case[key] for case in report[name].values()),value)
        self.assertEqual(max(case['extra_clocks']for case in report['shop'].values()),2856)
        self.assertEqual(max(case['max_beam_delta']for case in report['settings'].values()),14)
