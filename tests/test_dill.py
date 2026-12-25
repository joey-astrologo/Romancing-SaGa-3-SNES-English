from copy import deepcopy
from html.parser import HTMLParser
import json
import unittest
from urllib.parse import unquote,urlsplit
from tools import dill_preview as preview

d,root=preview.d,preview.root
tracker=d.r.WORK/'story-map/dill'


class DillTest(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((root/'results.json').read_text())

    def test_images(self):
        builds=d.images()
        self.assertTrue(all(v==d.read(k)for k,v in builds.items()))
        self.assertEqual(builds['test'],preview.TARGET.read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Dill image'):
            preview.stage(d.read('story'),self.data)

    def test_validation(self):
        preview.validate(self.data)
        for section,key,value in [('journey','frames',0),('sources','records',394),('guest','controller',0),
                                  ('mikhail','records',7),('storm','cases',{}),('battle','pictures',427),
                                  ('vendor','forget',self.data['vendor']['buy']),('batteries','imports',23),
                                  ('spells','distinct',41)]:
            with self.subTest(section=section,key=key),self.assertRaises(ValueError):
                bad=deepcopy(self.data)
                bad[section][key]=value
                preview.validate(bad)

    def test_ledger(self):
        data=json.loads((tracker/'records.json').read_text())
        self.assertEqual(data['sha256'],d.SHA)
        self.assertEqual(data['stats'],self.data['sources'])
        old=json.loads((tracker.parent/'sage/records.json').read_text())
        def ids(result):
            return {row[0] for scene in result['events']for row in scene['translated']}
        self.assertEqual(ids(old)-ids(data),set())
        self.assertEqual(ids(data)-ids(old),{58412,58414,58449,*d.storm.PAGES,*d.guard.PAGES})
        for n,count in ((0x840,12),(0x844,5),(0x845,3)):
            self.assertEqual(len(data['events'][n]['translated']),count)
            self.assertTrue(data['events'][n]['seen'])

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        for folder in (root,root/'storm',root/'combat',root/'vendor',root/'spells',root/'mikhail',tracker):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((folder/unquote(parts.path)).is_file(),(folder,url))

    def test_routing(self):
        self.assertEqual(preview.suite.probes(),self.data['routing'])
