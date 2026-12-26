import unittest

from tools import iris_pilot as pilot, iris_report, iris_stage, expanded_patch, field_progress
from tools import azalea_routes, cumin_progress
import json


class IrisIntegration(unittest.TestCase):
    def test_replay_and_report(self):
        self.assertEqual(iris_stage.verify(), iris_report.evidence())
        self.assertEqual(iris_report.render(), (pilot.ROOT/'index.html').read_text())

    def test_no_overlap(self):
        base = pilot.parent()
        layers = pilot.layers(base)
        self.assertEqual(pilot.read(),pilot.build())
        edits = layers['gardenia'] + layers['freesia'] + layers['dahlia']
        with self.assertRaisesRegex(ValueError, 'Collision'):
            pilot.yew.join(base,base,edits + edits[:1])

    def test_new_scripts_and_reused_lines(self):
        tracker = json.loads((cumin_progress.TRACKER/'records.json').read_text())
        base = field_progress.Coverage.from_tracker(tracker)
        old = set().union(*(set(row['events']) for row in azalea_routes.additions()))
        self.assertTrue(old.isdisjoint(set(pilot.gardenia.NATIVE) | set(pilot.freesia.NATIVE)))
        self.assertEqual(set(pilot.freesia.LINES) & base.records, set(pilot.freesia.INHERITED))
        self.assertEqual(set(pilot.freesia.NATIVE) & (base.scripts|old), {0x631})
        self.assertTrue(set(pilot.gardenia.NATIVE).isdisjoint(base.scripts|old|set(pilot.freesia.NATIVE)))
        self.assertEqual(len(set(pilot.gardenia.RECORDS+pilot.freesia.LINES)-base.records),67)

    def test_final_cartridge(self):
        final = iris_stage.approved()
        self.assertEqual(iris_stage.verify_spacing(),json.loads((iris_stage.APPROVED/'verified.json').read_text()))
        self.assertEqual(final,(expanded_patch.latest.DEST/'RS3-English-Iris-ExHiROM.sfc').read_bytes())
        data=(expanded_patch.latest.DEST/'RS3-JP-v1.1-to-English-Iris-ExHiROM.ips').read_bytes()
        self.assertEqual(expanded_patch.apply(pilot.r.rom_bytes(),data),final)
        edits={i for i,(x,y) in enumerate(zip(pilot.read(),final)) if x!=y}
        for offset in (0xffdc,0x40ffdc):
            edits.difference_update(range(offset,offset+4))
        self.assertEqual(edits,set(iris_stage.beats.LOCATIONS[1:]))

    def test_patch(self):
        image = pilot.read()
        source = pilot.r.rom_bytes()
        data = expanded_patch.encode(source,image,pilot.SHA)
        self.assertEqual(pilot.r.sha(data),iris_stage.PATCH)
        self.assertEqual(expanded_patch.apply(source,data),image)
