"""Combined proof, regression boundaries and private cartridge staging."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from tools import rosemary as z, rosemary_preview as preview, rosemary_checks as checks


class Rosemary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((z.FINAL/'results.json').read_text())

    def test_all_layers(self):
        self.assertEqual({k:z.r.sha(v)for k,v in z.images().items()},z.HASHES)
        self.assertEqual(z.read(),preview.TARGET.read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Rosemary image'):
            preview.stage(z.read('army'),self.report)
        with TemporaryDirectory()as tmp:
            dest=Path(tmp)/'keep.sfc'
            dest.write_bytes(b'untouched')
            with patch.object(preview,'TARGET',dest),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(z.read(),self.report)
            self.assertEqual(dest.read_bytes(),b'untouched')

    def test_army(self):
        self.assertEqual(checks.army.verify(),self.report['army'])
        with self.assertRaisesRegex(ValueError,'Incorrect order graphic at 32561'):
            with patch.object(checks.army.m,'WINDOWS',((32561,34014),)):
                checks.army.verify()

    def test_town(self):
        self.assertEqual(checks.town(),self.report['town'])
        self.assertEqual(self.report['sources']['both'],87)
        self.assertEqual(self.report['sources']['scripts'],150)
        self.assertEqual(self.report['sources']['records'],457)

    def test_chosen_speakers(self):
        actual=checks.gates.verify(z.ROOT/'gates',z.read('silent'),z.read(),routes=False)
        self.assertEqual(actual,self.report['gates'])
        self.assertEqual(24,len(actual['cases']))
        original=z.parent.read()
        self.assertEqual(original[0x410000:0x413c00],z.read()[0x410000:0x413c00])
        self.assertEqual((z.FINAL/'selector/lookups.tsv').read_bytes(),
                         (z.parent.FINAL/'selector/lookups.tsv').read_bytes())

    def test_titles(self):
        result=z.battle.verify(z.ROOT/'battle',z.read('combat'),z.read())
        self.assertEqual(result,self.report['battle'])
        self.assertEqual(checks.squall(),self.report['squall'])
        self.assertEqual(z.battle.verify_wide(z.FINAL/'keyboard/camp',z.read()),self.report['wide'])

    def test_incomplete(self):
        preview.validate(self.report)
        for keys in (('squall','pictures'),('army','orders','natural'),('army','changes'),('army','formation','menus'),
                     ('army','victories','identical'),('gates','transfer'),('gates','marks'),
                     ('battle','monika','visible'),('battle','memory'),('safety','saves','reloads'),
                     ('sources','scripts'),('gates','cases','Katarina','photos'),('wide','sarah')):
            changed=deepcopy(self.report)
            d=changed
            for key in keys[:-1]:
                d=d[key]
            d[keys[-1]]-=1
            with self.subTest(keys=keys),self.assertRaises(ValueError):
                preview.validate(changed)

    def test_local_links(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        for folder in (z.FINAL,z.FINAL/'spells',z.ROOT/'gates',z.ROOT/'battle',z.r.WORK/'story-map/rosemary',
                       *(checks.army.ROOT/k for k in ('six','orders','formation'))):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((folder/unquote(parts.path)).is_file(),(folder,url))
