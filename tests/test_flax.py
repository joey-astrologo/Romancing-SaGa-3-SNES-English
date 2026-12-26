import json
import re
import unittest
from tools import flax as u, flax_stage as stage, flax_report as report, firefly_run as run


class Flax(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        base,image=u.l.read(),u.read()
        fmt=u.a.f.slot
        self.assertEqual({k for k in range(3072)if image[fmt(k):fmt(k)+5]!=base[fmt(k):fmt(k)+5]},
                         {0x54e,0x540,0x541,*range(0x53a,0x53f),*range(0x521,0x527)})
        town,story,shop=u.layers()
        self.assertEqual([len(part['marks'])for part in (town,story,shop)],[272,667,531])
        self.assertEqual(len(story['pauses']),33)
        self.assertEqual(u.f.width('My name is @.'),138)
        self.assertEqual(u.r.sha(u.cold_inputs()[0]),'ed156be09b2df3c530ac4004fe83f07b6b4f5a5b52ec549ae4a46851c657550b')
        self.assertEqual(len(run.inputs(True)[1])-len(run.inputs(False)[1]),4)
        for marker in (story['marks'][0],shop['marks'][0]):
            with self.assertRaisesRegex(ValueError,'Repeated 75 marker'):
                u.c.edits(u.n.read(),[marker,marker])
        corrupted=bytearray(u.n.read())
        corrupted[0x3b707b]^=1
        with self.assertRaises(ValueError):
            u.f.event(corrupted)

    def test_report(self):
        page=report.render()
        self.assertEqual(page.count('<img '),90)
        def validate(folder,text):
            self.assertEqual(text,(folder/'index.html').read_text())
            for url in re.findall(r'(?:href|src)="([^"]+)"',text):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',text)
                else:
                    self.assertTrue((folder/url).is_file(),url)
        validate(u.ROOT,page)
        for key,module in [('town',stage.foxglove_town_check),('workshop',stage.foxglove_craft_check)]:
            path=u.FINAL/key
            validate(path,module.gallery(path))
