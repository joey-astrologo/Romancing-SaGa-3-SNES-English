from unittest import TestCase
from tools import pidona_muse as m


class PidonaMuse(TestCase):
    def test_script(self):
        base=m.n.read()
        info=m.compile_event(base)
        self.assertEqual(info['events'],{0x531:(0x534cc0,0x534fe2)})
        self.assertEqual(len(info['marks']),136)
        self.assertEqual(info['script'].count(bytes.fromhex('3900')),1)
        self.assertEqual([info['script'][p-m.START] for p in info['pauses']],[44]*7)
        image=m.build(base)
        self.assertEqual(m.r.sha(image),m.SHA)
        self.assertEqual(image[0x447698:0x44786f],base[0x447698:0x44786f])
        with self.assertRaisesRegex(ValueError,'Occupied door'):
            m.build(image)

    def test_paired_runs(self):
        v=m.verify()
        self.assertEqual(v['routing'],dict(slots=3072,bank53=2901,bank55=391,samples=229379))
        self.assertEqual(v['frames'],42840)
        self.assertEqual(v['waits']['natural'],[317,530,727,970,1288,1552,1763])
        self.assertEqual(v['waits']['default-Sarah'][4],1286)
        self.assertEqual(v['waits']['typed-WWWWWWWW'][4],1292)

    def test_same_spelling(self):
        from PIL import Image,ImageChops
        root=m.ROOT/'aligned'
        for name in set(m.DEFAULTS).intersection(m.TYPED):
            for tick in (1490,1710):
                screens=[]
                for kind in ('default','typed'):
                    path=f'{kind}-{name}/t{tick}.png'
                    with Image.open(root/path) as current, Image.open(m.ROOT/'paired/base'/path) as old:
                        screens.append(current.convert('RGB'))
                        if tick==1490:
                            # The blinking prompt follows the original name-dependent timing.
                            area=(232,88,240,96)
                            self.assertEqual(current.crop(area).tobytes(),old.crop(area).tobytes())
                bounds=ImageChops.difference(*screens).getbbox()
                self.assertEqual(bounds,(232,90,240,95) if tick==1490 else None)
