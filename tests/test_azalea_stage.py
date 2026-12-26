import json
import unittest

from tools import azalea_routes as routing, azalea_stage as stage, expanded_patch


class AzaleaStage(unittest.TestCase):
    def test_verified(self):
        image = stage.image()
        report = json.loads((stage.ROOT/'verified.json').read_text())
        self.assertEqual(stage.verify(image), report)
        rom = expanded_patch.latest.DEST / 'RS3-English-Azalea-ExHiROM.sfc'
        ips = expanded_patch.latest.DEST / 'RS3-JP-v1.1-to-English-Azalea-ExHiROM.ips'
        self.assertEqual(rom.read_bytes(), image)
        self.assertEqual(expanded_patch.apply(stage.r.rom_bytes(), ips.read_bytes()), image)

    def test_marker_collisions_and_boundaries(self):
        old = routing.evidence(routing.REFERENCE, routing.cumin.SHA)
        batch = dict(events={0x847: (0x422728, 0x422730)}, marks=[0x422729])
        data, count = routing.expected(old, [batch])
        self.assertEqual(count, 1)
        self.assertEqual(data['markers/routes.bin'][0x2729:0x272b], b'10')
        for bad in ([batch, batch], [dict(batch, marks=[0x422730])],
                    [dict(batch, marks=[0x422729]*2)],
                    [batch, dict(batch, events={0x846: (0x42272a, 0x422730)})]):
            with self.assertRaises(ValueError):
                routing.expected(old, bad)
