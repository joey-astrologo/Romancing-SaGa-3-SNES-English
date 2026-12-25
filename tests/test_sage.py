import base64
from copy import deepcopy
from html.parser import HTMLParser
import json
from unittest import TestCase
from urllib.parse import unquote,urlsplit

from tools import sage_preview as preview
from tools import chestnut_spells

suite,t,b=preview.suite,preview.t,preview.b
s=preview.s
root=s.FINAL
tracker=b.r.WORK/'story-map/sage'


class SageCase(TestCase):
    def setUp(self):
        self.data=json.loads((root/'results.json').read_text())

    def test_private_cartridge(self):
        group=s.images()
        self.assertEqual(group['test'],preview.TARGET.read_bytes())
        for key,rom in group.items():
            self.assertEqual(rom,(root/(key+'.sfc')).read_bytes())
        self.assertEqual(b.r.sha(group['test']),s.SHA)

    def test_guards(self):
        preview.validate(self.data)
        with self.assertRaisesRegex(ValueError,'Wrong Sage image'):
            preview.stage((root/'no_menu.sfc').read_bytes(),self.data)
        for group,key,value in [('journey','buttons',[1]),('sources','records',381),
                                ('guest','controller',0),('sarah','samples',32),
                                ('inn','inn/1',{}),('safety','boot',[]),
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
        self.assertEqual(suite.sarah(),self.data['sarah'])
        self.assertEqual(suite.exits(),{int(k):v for k,v in self.data['exits'].items()})
        self.assertEqual(self.data['journey']['money'][-1],[130221,2620])

    def test_ledger(self):
        obj=json.loads((tracker/'records.json').read_text())
        self.assertEqual(obj['sha256'],s.SHA)
        self.assertEqual(obj['stats'],self.data['sources'])
        record=obj['events'][0x4dd]
        self.assertEqual(record['seen'],{'thomas':76521})
        self.assertEqual([r[0] for r in record['translated']],[45937,45942,45965,*s.bedroom.PAGES])
        self.assertEqual(record['leads'],[])

    def test_brightness(self):
        self.assertEqual(chestnut_spells.PHASES[s.SHA],chestnut_spells.PHASES[t.TUNED])
        self.assertEqual(suite.spells()['spells'],self.data['spells'])

    def test_local_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(value for key,value in attrs if key in ('src','href'))
        for folder in (root,root/'combat',root/'warehouse',root/'guest',root/'spells',tracker,s.ROOT):
            urls=set()
            Links().feed((folder/('progress.html' if folder==s.ROOT else 'index.html')).read_text())
            if folder==root:
                self.assertIn('results.json',urls)
                self.assertIn('guest/walk/t78033.png',urls)
            for url in urls:
                if url.startswith('data:image/png;base64,'):
                    raw=base64.b64decode(url.split(',',1)[1],validate=True)
                    self.assertTrue(raw.startswith(b'\x89PNG\r\n\x1a\n'))
                else:
                    parsed=urlsplit(url)
                    if not parsed.scheme and parsed.path:
                        self.assertTrue((folder/unquote(parsed.path)).is_file(),(folder,url))
