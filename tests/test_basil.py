import base64
from copy import deepcopy
from html.parser import HTMLParser
import json
from unittest import TestCase
from urllib.parse import unquote,urlsplit

from tools import basil_preview as preview
from tools import chestnut_spells

suite,b=preview.suite,preview.b
root=b.FINAL
tracker=b.r.WORK/'story-map/basil'


class BasilCase(TestCase):
    def setUp(self):
        self.data=json.loads((root/'results.json').read_text())

    def test_private_cartridge(self):
        group=b.images()
        self.assertEqual(group['test'],preview.TARGET.read_bytes())
        for key,rom in group.items():
            self.assertEqual(rom,(root/(key+'.sfc')).read_bytes())
        self.assertEqual(b.r.sha(group['test']),b.SHA)

    def test_guards(self):
        preview.validate(self.data)
        with self.assertRaisesRegex(ValueError,'Wrong Basil image'):
            preview.stage((root/'no_menu.sfc').read_bytes(),self.data)
        for group,key,value in [('journey','buttons',[]),('sources','records',381),
                                ('branches','4E0',0),('names','WWWWWWWW',32),
                                ('journal','trial',b.q.DIGESTS['A']),('safety','boot',[]),
                                ('batteries','imports',23),('spells','distinct',41)]:
            bad=deepcopy(self.data)
            bad[group][key]=value
            with self.subTest(group=group),self.assertRaises(ValueError):
                preview.validate(bad)
        bad=deepcopy(self.data)
        bad['exits']['0']['later']=1
        with self.assertRaisesRegex(ValueError,'Different encounters'):
            preview.validate(bad)

    def test_controller_and_names(self):
        self.assertEqual(json.loads(json.dumps(suite.journey())),self.data['journey'])
        self.assertEqual(suite.names(),self.data['names'])
        self.assertEqual(b.castle.branches(root,b.SHA),self.data['branches'])
        self.assertEqual(self.data['journey']['money'][-1],[130221,2620])

    def test_ledger(self):
        obj=json.loads((tracker/'records.json').read_text())
        self.assertEqual(obj['sha256'],b.SHA)
        self.assertEqual(obj['stats'],self.data['sources'])
        for event,rows,seen in [(0x4df,[46063],{'thomas':75260}),(0x4e0,[46071],{}),
                                (0xb5e,list(b.sinon.PAGES),{'thomas':112356})]:
            recorded=obj['events'][event]
            self.assertEqual(recorded['seen'],seen)
            self.assertEqual([r[0] for r in recorded['translated']],rows)

    def test_unchanged_lighting(self):
        self.assertEqual(chestnut_spells.PHASES[b.SHA],chestnut_spells.PHASES[b.q.DIGESTS['A']])
        def logs(path):
            return {f.relative_to(path):f.read_bytes() for f in path.rglob('light.tsv')}
        pair=[logs(path/'spells')for path in (suite.reference,root)]
        self.assertEqual(len(pair[0]),80)
        self.assertEqual(*pair)

    def test_local_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(value for key,value in attrs if key in ('src','href'))
        for folder in (root,root/'combat',root/'journal',root/'spells',tracker,b.sinon.ROOT):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            if folder==root:
                self.assertIn('results.json',urls)
                self.assertIn('route/t113368.png',urls)
            for url in urls:
                if url.startswith('data:image/png;base64,'):
                    raw=base64.b64decode(url.split(',',1)[1],validate=True)
                    self.assertTrue(raw.startswith(b'\x89PNG\r\n\x1a\n'))
                else:
                    parsed=urlsplit(url)
                    if not parsed.scheme and parsed.path:
                        self.assertTrue((folder/unquote(parsed.path)).is_file(),(folder,url))
