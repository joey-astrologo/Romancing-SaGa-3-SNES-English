"""Recheck local Sorrel evidence, including the two isolated timing changes."""
from copy import deepcopy
from html.parser import HTMLParser
import json
import unittest
from urllib.parse import unquote,urlsplit
from tools import sorrel as v,sorrel_checks as proof,sorrel_audit as audit,sorrel_preview as preview
from tools import sorrel_spell as spell,marjoram_progress as progress


class Sorrel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((v.FINAL/'results.json').read_text())

    def compare(self,key,record):
        self.assertEqual(json.loads(json.dumps(record)),self.report[key])

    def test_images(self):
        self.assertEqual(v.images(),{key:v.read(key)for key in v.HASHES})
        self.assertEqual(v.c.read(),(v.r.WORK/'chervil-hardware/RS3-Chervil-ExHiROM.sfc').read_bytes())

    def test_letters(self):
        self.compare('ellen',proof.ellen())
        self.assertEqual(82,sum(case['windows']for case in self.report['ellen']['cases'].values()))

    def test_army(self):
        self.compare('army',proof.strategy())
        self.compare('memory',proof.memory.verify())
        self.assertEqual(87959,sum(self.report['memory'].values()))

    def test_battle(self):
        self.compare('matrix',proof.matrix())
        self.compare('blanking',spell.controls())
        self.compare('squall',proof.prior.prior.squall(build=v))
        for key,record in proof.growth().items():
            self.compare(key,record)

    def test_sources(self):
        self.assertEqual(progress.counts('sorrel')[0],(478,161,92,156))
        data=json.loads(audit.LEDGER.read_text())
        self.compare('sources',data['stats'])
        evidence=json.loads((audit.ROOT/'records.json').read_text())
        self.assertEqual(evidence['sha256'],v.SHA)
        self.assertEqual(evidence['events'],audit.classify(data,v.read()))
        self.assertEqual(evidence['source'],{str(k):p for k,p in audit.doorman(v.read()).items()})
        audit.capture()
        data['events'][0x532]['seen']={}
        with self.assertRaisesRegex(ValueError,'Changed script coverage'):
            audit.classify(data,v.read())
        with self.assertRaisesRegex(ValueError,'Wrong story trial'):
            audit.classify(data,v.c.read())

    def test_incomplete(self):
        preview.validate(self.report)
        for keys in [('memory','hall'),('memory','palace'),('army','pictures'),('army','samples'),
                     ('army','reference','phase'),('growth','notices'),('growth','cpu'),('matrix','fallback'),
                     ('matrix','states'),('matrix','translated'),('ellen','cases','walk','windows'),
                     ('ellen','cases','slow','frames',1),('ellen','cpu','identical'),('ellen','cpu','rejected'),
                     ('blanking','writes'),('blanking','max_clocks'),('blanking','controls'),('squall','logs'),
                     ('sources','both'),('sources','observed'),('sources','records'),('sources','scripts'),
                     ('routing',0,'bank53'),('safety','saves','reloads'),('spells','writes')]:
            altered=deepcopy(self.report)
            d=altered
            for key in keys[:-1]:
                d=d[key]
            d[keys[-1]]-=1
            with self.subTest(keys=keys),self.assertRaises(ValueError):
                preview.validate(altered)
        for section,key in [('growth','control'),('army','sha256'),('ellen','trial'),('journey','sha256')]:
            altered=deepcopy(self.report)
            altered[section][key]=v.c.SHA
            with self.subTest(section=section),self.assertRaises(ValueError):
                preview.validate(altered)

    def test_review_links(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(val for key,val in attrs if key in ('src','href'))
        for directory in (v.FINAL,v.ROOT/'battle',v.ROOT/'ellen',audit.ROOT,
                          audit.LEDGER.parent,v.FINAL/'spells'):
            html=(directory/'index.html').read_text()
            urls=set()
            Links().feed(html)
            self.assertTrue(urls)
            for url in urls:
                u=urlsplit(url)
                if u.scheme=='data':
                    continue
                self.assertFalse(u.scheme,url)
                target=directory/unquote(u.path)
                if u.path:
                    self.assertTrue(target.is_file(),(directory,url))
                if u.fragment:
                    self.assertIn(f'id="{u.fragment}"',target.read_text()if u.path else html)
