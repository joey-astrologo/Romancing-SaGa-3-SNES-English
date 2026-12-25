import base64
from html.parser import HTMLParser
import json
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import urlsplit, unquote

from tools import anise_preview as preview, anise_suite as suite

a, r, root = preview.a, preview.r, preview.ROOT
tracker = r.WORK/'story-map/anise'


class AniseCase(TestCase):
    def test_rebuild(self):
        images = a.images()
        self.assertEqual({k:r.sha(v) for k,v in images.items()}, a.DIGESTS)
        for key, image in images.items():
            self.assertEqual(image, a.read(key))
        self.assertEqual(images['test'], preview.TARGET.read_bytes())

    def test_source_and_routing_guards(self):
        base = a.road.parent()
        for event in a.road.PAGES:
            edits = a.road.event(base, event)['edits']
            for address in [a.road.t.SCRIPTS[event][0], *(e[0] for e in edits)]:
                bad = bytearray(base)
                bad[address] ^= 1
                with self.subTest(event=event, address=address), self.assertRaises(ValueError):
                    a.road.event(bytes(bad), event)

    def test_controller(self):
        result = a.route_check()
        self.assertEqual(json.loads(json.dumps(result)), json.loads((root/'route/results.json').read_text()))
        self.assertEqual(len(result['victories']), 13)
        self.assertEqual(result['money'][-1][1], 2620)
        with patch.object(a.road,'readable',side_effect=lambda tape:tape):
            with self.assertRaisesRegex(ValueError,'controller recording'):
                a.route_check()

    def test_tracker(self):
        data = json.loads((tracker/'records.json').read_text())
        self.assertEqual(data['sha256'], a.SHA)
        self.assertEqual(data['stats']['routes']['thomas'], 64)
        for event,start,limit,line,tick in [(0x4e1,'535640','5357E9',46082,75267),
                                           (0x4cc,'536078','5361DE',58223,122974)]:
            row = data['events'][event]
            self.assertEqual((row['event'],row['start'],row['limit']), (f'{event:03X}',start,limit))
            self.assertEqual(row['seen'], {'thomas':tick})
            self.assertEqual([item[0] for item in row['translated']], [line])

    def test_controls_and_repeat(self):
        report = json.loads((root/'results.json').read_text())
        self.assertEqual(suite.timing(), report['timing'])
        forms = suite.n.settings.forms
        repeat = root/'repeat/one/trial'
        result = forms.verify(root/'formation',a.read(),repeat_one=repeat)
        self.assertEqual(json.loads(json.dumps(result)), report['formation'])
        with self.assertRaisesRegex(ValueError,'recording tail'):
            forms.verify(root/'formation',a.read(),repeat_one=root/'formation/one/trial')

    def test_stage_guards(self):
        report = json.loads((root/'results.json').read_text())
        preview.validate(report)
        with self.assertRaisesRegex(ValueError,'Unexpected Anise'):
            preview.stage(a.read('no-road'),report)
        for name,entry in [('sources',dict(both=69)),('road',dict(street=804)),
                           ('combat',dict(image=a.DIGESTS['no-names'])),('formation',dict(corrected=False)),
                           ('roster',dict(control=a.SHA)),('batteries',dict(imports=23))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                preview.validate({**report,name:{**report[name],**entry}})

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                paths.extend(value for key,value in attrs if key in ('src','href'))
        for folder in (root,root/'route',root/'roster',root/'combat',root/'spells',tracker):
            paths = []
            Links().feed((folder/'index.html').read_text())
            if folder == root:
                self.assertIn('route/index.html', paths)
                self.assertIn('results.json', paths)
            for url in set(paths):
                if url.startswith('data:image/png;base64,'):
                    payload = base64.b64decode(url.split(',',1)[1], validate=True)
                    self.assertTrue(payload.startswith(b'\x89PNG\r\n\x1a\n'))
                else:
                    parts = urlsplit(url)
                    if parts.path and not parts.scheme:
                        self.assertTrue((folder/unquote(parts.path)).is_file(), (folder,url))
