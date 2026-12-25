from unittest import TestCase

from tools import clove, clove_forge as t


class CloveForge(TestCase):
    def test_overlay(self):
        control,trial=t.images()
        self.assertEqual(t.composition(control,trial),(clove.DIGESTS['no-forge'],clove.SHA))
        self.assertEqual(t.forge.source(control),t.forge.source(trial))
        self.assertEqual([(p,len(data)) for p,data in t.forge.edits(t.forge.base())],
                         [(0x5a8af,5),(0x5b214,5),(0x5ae600,96),(0x5ae700,192),(0x5ae800,576)])
        with self.assertRaises(ValueError):
            t.composition(t.forge.base(),trial)
        with self.assertRaises(ValueError):
            t.composition(control,control)

    def test_shop_visits(self):
        result=t.verify()
        self.assertEqual(result['trial'],clove.SHA)
        self.assertEqual(result['source']['system_807'],('が必要です。','required.'))
        self.assertFalse(result['source']['empty_match'])
        routes=result['routes']
        self.assertEqual(routes['ready'],dict(states=1666,prompts=4,extra_dma=4,
                                              extra_clocks=2340,snapshots=12,transient=11))
        self.assertEqual(routes['empty'],dict(states=1066,prompts=2,extra_dma=0,
                                              extra_clocks=0,snapshots=8,transient=11))

    def test_door_keeps_reference(self):
        # Verify the new dialogue overlay separately against both prior captures.
        for side in ('control','trial'):
            for mode in t.forge.MODES:
                before=t.forge.ROOT/'final'/side/mode
                after=t.ROOT/side/mode
                self.assertEqual(t.r.read_trace(before),t.r.read_trace(after))
                pairs=[(frame,ext) for frame in t.forge.SCENES[mode] for ext in ('party','video','vram')]
                pairs.extend((frame,ext)for frame in range(958,969)for ext in ('oam','initial'))
                for frame,ext in pairs:
                    name=f'{frame}.{ext}'
                    with self.subTest(side=side,mode=mode,file=name):
                        self.assertEqual(t.r.sha((before/name).read_bytes()),
                                         t.r.sha((after/name).read_bytes()))
