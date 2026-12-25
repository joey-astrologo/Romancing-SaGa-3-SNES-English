import base64
from copy import deepcopy
from html.parser import HTMLParser
import json
from unittest import TestCase
from urllib.parse import unquote,urlsplit

from tools import thyme_preview as preview
from tools import chestnut_spells

suite,t,b=preview.suite,preview.t,preview.b
root=t.ALIGNED
tracker=b.r.WORK/'story-map/thyme'


class ThymeCase(TestCase):
    def setUp(self):
        self.data=json.loads((root/'results.json').read_text())

    def test_private_cartridge(self):
        group=t.images(aligned=True)
        self.assertEqual(group['test'],preview.TARGET.read_bytes())
        for key,rom in group.items():
            self.assertEqual(rom,(root/(key+'.sfc')).read_bytes())
        self.assertEqual(b.r.sha(group['test']),t.TUNED)

    def test_guards(self):
        preview.validate(self.data)
        with self.assertRaisesRegex(ValueError,'Wrong Thyme image'):
            preview.stage((root/'no_menu.sfc').read_bytes(),self.data)
        for group,key,value in [('journey','buttons',[]),('sources','records',381),
                                ('castle','assisted',0),('names','WWWWWWWW',32),
                                ('lighting','none',0),('safety','boot',[]),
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
        self.assertEqual(json.loads(json.dumps(suite.journey(root))),self.data['journey'])
        self.assertEqual(suite.thyme_names.verify(root),self.data['names'])
        self.assertEqual(suite.exits(root),{int(k):v for k,v in self.data['exits'].items()})
        self.assertEqual(self.data['journey']['money'][-1],[130221,2620])

    def test_ledger(self):
        obj=json.loads((tracker/'records.json').read_text())
        self.assertEqual(obj['sha256'],t.TUNED)
        self.assertEqual(obj['stats'],self.data['sources'])
        for event,rows,seen in [(0x4da,[45770],{'thomas':76198}),(0x4db,[45855],{}),
                                (0x84b,list(t.k.PAGES),{'sarah':6073,'thomas':6494})]:
            recorded=obj['events'][event]
            self.assertEqual(recorded['seen'],seen)
            self.assertEqual([r[0] for r in recorded['translated']],rows)

    def test_brightness(self):
        self.assertNotEqual(chestnut_spells.PHASES[t.TUNED],chestnut_spells.PHASES[b.SHA])
        lighting=suite.spells(root)['lighting']
        self.assertEqual(lighting,{'assisted/cb':9,'assisted/b9':9,'none':56})

    def test_local_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(value for key,value in attrs if key in ('src','href'))
        for folder in (root,root/'combat',root/'equipment',root/'castle',root/'combat/lighting',root/'spells',tracker,root/'kitchen'):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            if folder==root:
                self.assertIn('results.json',urls)
                self.assertIn('route/t6899.png',urls)
            for url in urls:
                if url.startswith('data:image/png;base64,'):
                    raw=base64.b64decode(url.split(',',1)[1],validate=True)
                    self.assertTrue(raw.startswith(b'\x89PNG\r\n\x1a\n'))
                else:
                    parsed=urlsplit(url)
                    if not parsed.scheme and parsed.path:
                        self.assertTrue((folder/unquote(parsed.path)).is_file(),(folder,url))
