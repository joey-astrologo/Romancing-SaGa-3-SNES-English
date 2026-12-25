import base64
from html.parser import HTMLParser
import json
from unittest import TestCase
from urllib.parse import urlsplit, unquote

from tools import saffron_preview as p

root, q = p.root, p.q
tracker = p.r.WORK/'story-map/saffron-a'


class SaffronCase(TestCase):
    def setUp(self):
        self.report = json.loads((root/'results.json').read_text())

    def test_routes(self):
        for layout in ('A', 'C'):
            with self.subTest(layout=layout):
                observed = json.loads(json.dumps(q.verify(layout)))
                saved = json.loads((q.TIMED/layout/'verified.json').read_text())
                self.assertEqual(observed, saved)
                if layout == 'A':
                    self.assertEqual(observed, self.report['journey'])
                    self.assertEqual(q.read(root, layout), p.TARGET.read_bytes())

    def test_campaign(self):
        for key, check, arg in [('town', p.suite.town, 'A'), ('palace', p.suite.palace, 'A'),
                                ('wallet', p.suite.saffron_forest.wallet, root),
                                ('exits', p.suite.saffron_forest.exits, root)]:
            with self.subTest(key=key):
                self.assertEqual(json.loads(json.dumps(check(arg))), self.report[key])

    def test_records(self):
        data = json.loads((tracker/'records.json').read_text())
        self.assertEqual(data['sha256'], p.digest)
        self.assertEqual(data['stats'], self.report['sources'])
        self.assertIn(p.progress(self.report), (root/'index.html').read_text())
        for event, stamp, ids in [
                (0x4D8, 72896, [45561]), (0x4D9, 73383, [45591,45617,45640,45658,45670]),
                (0x4E2, 109157, [46106,46119]), (0x4C9, 119392, [58118,58167,58178])]:
            row = data['events'][event]
            self.assertEqual(row['seen'], {'thomas':stamp})
            self.assertEqual([entry[0] for entry in row['translated']], ids)

    def test_stage_guards(self):
        p.validate(self.report)
        with self.assertRaisesRegex(ValueError, 'Wrong Saffron trial image'):
            p.stage((root/'no_battle.sfc').read_bytes(), self.report)
        for name, entry in [('sources',dict(records=376)), ('journey',dict(street=803)),
                            ('formation',dict(corrected=False)), ('batteries',dict(imports=23)),
                            ('equipment',dict(trial=q.DIGESTS['C'])), ('margins',dict(centered=15)),
                            ('exits',{'0':dict(self.report['exits']['0'], pairs=119)})]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                p.validate({**self.report, name:{**self.report[name], **entry}})

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self, tag, attrs):
                paths.extend(value for key,value in attrs if key in ('src','href'))
        folders = [root, root/'combat', root/'equipment', root/'spells', tracker, q.port.ROOT]
        for file in [folder/'index.html' for folder in folders] + [q.s.ROOT/'castle.html']:
            paths = []
            Links().feed(file.read_text())
            for url in set(paths):
                if url.startswith('data:image/png;base64,'):
                    payload = base64.b64decode(url.split(',',1)[1], validate=True)
                    self.assertTrue(payload.startswith(b'\x89PNG\r\n\x1a\n'))
                else:
                    parts = urlsplit(url)
                    if parts.path and not parts.scheme:
                        self.assertTrue((file.parent/unquote(parts.path)).is_file(), (file,url))
