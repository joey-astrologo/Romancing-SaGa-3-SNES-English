from unittest import TestCase
from tools import inn_dialogue as t


class MyulesInn(TestCase):
    def test_overlay(self):
        base=t.SOURCE.read_bytes()
        for layout,digest in t.VERSIONS.items():
            image=t.build(base,layout)
            self.assertEqual(t.r.sha(image),digest)
            self.assertEqual(image[0x531fd8:0x532000],base[0x531fd8:0x532000])
            self.assertEqual(image[t.m.fare.SLOT:t.m.fare.SLOT+5],base[t.m.fare.SLOT:t.m.fare.SLOT+5])
            info=t.compile_event(base,layout)
            self.assertEqual(t.port.p.x.markers(image),info['bits'])
            self.assertEqual(len(info['marks']),44)
            self.assertEqual(info['script'][-3:],bytes.fromhex('272a2a'))
            self.assertEqual(image[info['events'][0x882][1]],0)
        with self.assertRaisesRegex(ValueError,'Invalid inn'):
            t.build(base,'tight')
        with self.assertRaisesRegex(ValueError,'Expected shared'):
            t.build(t.m.fare.SOURCE.read_bytes())

    def test_rooms_and_dialogue(self):
        v=t.verify()
        self.assertEqual(v['lines'],[41002,41022,41024,41080])
        for data in v['layouts'].values():
            self.assertEqual(data['routing'],dict(slots=3072,bank53=2540,bank55=391,samples=229379))
            self.assertEqual(set(data['cases']),set(t.MODES))
            self.assertEqual(sum(row['frames']for row in data['cases'].values()),24135)

    def test_wrong_layout_or_speaker(self):
        folder=t.EVIDENCE/'wide/0'
        for layout,mode in (('original','0'),('wide','male'),('wide','1')):
            with self.assertRaisesRegex(ValueError,'Changed price'):
                t.lettering(folder,layout,mode)

    def test_wrong_wallet(self):
        with self.assertRaisesRegex(ValueError,'balance'):
            t.read(t.EVIDENCE/'wide/male',t.VERSIONS['wide'],'0')
