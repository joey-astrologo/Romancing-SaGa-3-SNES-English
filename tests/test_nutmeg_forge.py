from unittest import TestCase
from tools import nutmeg_forge as t


class ForgeTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.base()

    def test_sources(self):
        evidence=t.source(self.base)
        self.assertEqual(evidence['sfc'],['が必要','ただいま準備中です'])
        self.assertEqual(evidence['system_807'],('が必要です。','required.'))
        self.assertFalse(evidence['empty_match'])
        self.assertEqual([evidence[key] for key in ('strings','messages','assets')],[5475,5997,18])

    def test_separation(self):
        first=t.apply(self.base,proposal=False)
        both=t.apply(self.base,proposal=True)
        self.assertEqual(t.r.sha(first),t.REQUIRED)
        self.assertEqual(t.r.sha(both),t.SHA)
        self.assertEqual(first[0x5a8af:0x5a8b4],self.base[0x5a8af:0x5a8b4])
        self.assertEqual(first[0x5ae640:0x5ae700],self.base[0x5ae640:0x5ae700])
        self.assertEqual(first[0x5ae800:0x5af000],self.base[0x5ae800:0x5af000])
        self.assertEqual(first[0x5b214:0x5b219],both[0x5b214:0x5b219])
        self.assertEqual(first[0x5ae600:0x5ae640],both[0x5ae600:0x5ae640])
        self.assertEqual([len(data)for data in t.packets()],[192,576])
        with self.assertRaises(ValueError):
            t.apply(first)

    def test_paired_visits(self):
        report=t.verify()
        for name in ('trial_routes','required_routes'):
            data=report[name]
            self.assertEqual([sum(row[k]for row in data.values())for k in
                              ('prompts','extra_dma','states','snapshots','transient')],
                             [6,4,2732,20,22])
            self.assertEqual(data['ready']['extra_clocks'],2340)
            self.assertEqual(data['empty']['extra_clocks'],0)
