"""The fourth notice restores Ellen's route and leaves the first three intact."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless

from tools import marjoram_knee as j


class MarjoramKnee(TestCase):
    def test_old_notices(self):
        self.assertEqual([tick for shots in j.TITLES.values() for tick,_ in shots],list(j.m.SHOTS))
        self.assertEqual([title for shots in j.TITLES.values() for _,title in shots],
                         [item[3] for item in j.m.META])
        self.assertEqual([len(j.vf.window(name)) for name in j.k.NAMES],[120,120])

    def test_ledger_requires_every_tick(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            data=b'25000 256 224 frame\n25002 256 224 next\n'
            (p/'phase.tsv').write_bytes(data)
            with self.assertRaisesRegex(ValueError,'Missing Ellen'):
                j.vf._ledger(p,j.r.sha(data))
            (p/'phase.tsv').write_bytes(data.replace(b'25002',b'25001'))
            with self.assertRaisesRegex(ValueError,'Different Ellen'):
                j.vf._ledger(p,j.r.sha(data))

    @skipUnless((j.f.FINAL/'test.sfc').exists(),'private Fennel required')
    def test_guard(self):
        image=j.f.read()
        self.assertEqual(j.r.sha(j.apply(image)),j.k.SHA)
        for pos in (0x2d146,0x3d2860,0x5eee39,0x5ef6a0,0x60d008,0x20d1c7):
            changed=bytearray(image)
            changed[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                j.apply(changed)

    @skipUnless((j.JOINED/'results.json').exists(),'private Marjoram evidence required')
    def test_joined(self):
        report=j.joined()
        self.assertEqual(report['trial'],'9d2c6468cc2e8ceb2d633aa72675198c80d8b3634332bed4809942ea5cdfa70e')
        self.assertEqual([report[name]['files']for name in j.TITLES],[100,72])
        self.assertEqual(sum(report[name]['samples']for name in j.TITLES),748)
        for key,first,restored in zip(j.k.NAMES,(25940,26420),(452,0)):
            self.assertEqual(report['ellen'][key]['motion'],dict(
                start=first,end=first+43,visible=44,raw=120,frames=12001,restored=restored))
        self.assertEqual((j.JOINED/'index.html').read_text().count('data:image/png;base64,'),10)
        for name in j.TITLES:
            same=j._same(j.ISOLATED/name,j.JOINED/name,name,j.k.SHA,report['trial'])
            self.assertEqual(same['digest'],report[name]['digest'])
