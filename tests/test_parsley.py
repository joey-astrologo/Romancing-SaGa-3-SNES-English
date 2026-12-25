"""Parsley integration, fresh evidence and focused negative checks."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from tools import parsley as p,parsley_preview as preview,parsley_checks as checks,parsley_town as town
from tools import fennel_input


class ParsleyTests(unittest.TestCase):
    def report(self):
        return json.loads((p.FINAL/'results.json').read_text())

    def test_cartridges(self):
        images=p.images()
        self.assertEqual({k:p.r.sha(v)for k,v in images.items()},dict(test=p.SHA,story=p.STORY,combat=p.COMBAT))
        self.assertEqual(images['test'],preview.TARGET.read_bytes())
        data=self.report()
        with self.assertRaisesRegex(ValueError,'Wrong Parsley image'):
            preview.stage(images['combat'],data)
        with TemporaryDirectory()as tmp:
            target=Path(tmp)/'other.sfc'
            target.write_bytes(b'existing')
            with patch.object(preview,'TARGET',target),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(images['test'],data)
            self.assertEqual(target.read_bytes(),b'existing')

    def test_directory(self):
        start,offset,n=p.EXTRA_BITMAPS[-1]
        image=p.read()
        scene=p.rescue.event(p.parent.read())
        self.assertEqual(scene['events'],{0x412:(0x53d000,0x53d396),0x413:(0x53d397,0x53d463)})
        self.assertEqual(image[0x41145a:0x411464],bytes.fromhex('00d05396d397d35363d4'))
        self.assertEqual([start+8*i+j for i,byte in enumerate(image[offset:offset+n])for j in range(8)if byte&(1<<j)],
                         scene['marks'])
        self.assertEqual(len(scene['marks']),202)

    def test_script_coverage(self):
        def load(name):
            return json.loads((p.r.WORK/'story-map'/name/'records.json').read_text())
        def ids(data):
            return {v[0]for event in data['events']for v in event['translated']}
        new,old=load('parsley'),load('oregano')
        self.assertEqual(new['stats'],self.report()['sources'])
        self.assertEqual(new['sha256'],p.SHA)
        self.assertEqual(ids(new)-ids(old),set(p.rescue.PAGES))
        self.assertFalse(ids(old)-ids(new))
        self.assertEqual(new['events'][0x412]['seen'],{'katarina':11122})
        self.assertEqual(new['events'][0x413]['seen'],{})
        self.assertEqual([line[0]for line in new['events'][0x413]['translated']],[62972])

    def test_schedule(self):
        old,new=map(fennel_input.town,(p.parent.read(),p.read()))
        self.assertEqual(new,{**old,**checks.walk.town()})
        self.assertEqual([new.get(t) for t in range(12293,12303)],[8]*4+[None]*6)
        self.assertEqual(checks.rescue(),self.report()['rescue'])
        self.assertEqual(town.verify(),self.report()['town'])

    def test_town_snapshots(self):
        a,b=bytearray(131072),bytearray(131072)
        a[0xd51d:0xd522],b[0xd51d:0xd522]=town.POINTER
        town.snapshot(bytes(a),bytes(b))
        for k in (0x78,0xd502,0xd51d,0xd522,0xf300):
            trial=b.copy()
            trial[k]^=1
            with self.subTest(k=hex(k)),self.assertRaises(ValueError):
                town.snapshot(bytes(a),bytes(trial))

    def test_reading_and_battle(self):
        data=self.report()
        self.assertEqual(checks.bedroom(),data['bedroom'])
        self.assertEqual(p.volley.parsley(),data['volley'])
        self.assertEqual(checks.oregano_battle_routes.all_routes(),data['battle_routes'])

    def test_incomplete_report(self):
        raw=self.report()
        preview.validate(raw)
        for keys in [('sources','scripts'),('rescue','pictures'),('rescue','inn','identical'),
                     ('rescue','cases','key2','waits'),('volley','sarah','visible'),('volley','monika','video'),
                     ('safety','saves','screens'),('safety','routing','arrival_marks')]:
            bad=deepcopy(raw)
            node=bad
            for key in keys[:-1]:
                node=node[key]
            node[keys[-1]]-=1
            with self.subTest(keys=keys),self.assertRaises(ValueError):
                preview.validate(bad)

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        for folder in (p.FINAL,p.FINAL/'spells',p.ROOT/'prison',p.ROOT/'battle',p.r.WORK/'story-map/parsley'):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((folder/unquote(parts.path)).is_file(),(folder,url))
