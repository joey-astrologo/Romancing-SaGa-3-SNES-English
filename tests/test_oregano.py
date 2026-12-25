"""Combined proof, including retired markers, the fast reader and exact inventories."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from tools import oregano as o,oregano_checks,oregano_preview as preview,oregano_town as town,fennel_input


class OreganoTrial(unittest.TestCase):
    def report(self):
        return json.loads((o.FINAL/'results.json').read_text())

    def test_rebuild(self):
        base,image=o.palace.overlay()
        self.assertEqual(image,o.read())
        self.assertEqual(base,o.parent.read())
        self.assertEqual(image,preview.TARGET.read_bytes())
        report=self.report()
        with self.assertRaisesRegex(ValueError,'Wrong Oregano image'):
            preview.stage(base,report)
        with TemporaryDirectory()as tmp:
            target=Path(tmp)/'existing'
            target.write_bytes(b'local')
            with patch.object(preview,'TARGET',target),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(image,report)
            self.assertEqual(target.read_bytes(),b'local')

    def test_events(self):
        image=o.read()
        a,b=map(lambda x:(x[0x414000:0x415000]),(o.parent.read(),image))
        changed={0x420000+8*i+j for i,(x,y)in enumerate(zip(a,b))for j in range(8)if (x^y)&1<<j}
        self.assertEqual(changed,set(o.palace.scene.OLD))
        self.assertTrue(all((x|y)==x for x,y in zip(a,b)))
        scene=o.palace.scene.event(o.parent.read())
        start,mask,n=o.EXTRA_BITMAPS[0]
        self.assertEqual(scene['marks'],[start+8*i+j for i,x in enumerate(image[mask:mask+n])for j in range(8)if x&1<<j])
        self.assertEqual(scene['events'],{0x40d:(0x53c300,0x53c9b2)})
        self.assertEqual(len(scene['marks']),319)

    def test_ledger(self):
        def read(key):
            return json.loads((o.r.WORK/'story-map'/key/'records.json').read_text())
        def records(data):
            return {row[0]for event in data['events']for row in event['translated']}
        old,new=read('marjoram'),read('oregano')
        self.assertEqual(new['sha256'],o.SHA)
        self.assertEqual(new['stats'],self.report()['sources'])
        added=set(o.palace.scene.PAGES)-{62684,62742}
        self.assertEqual(records(new)-records(old),added)
        self.assertEqual(records(old)-records(new),set())
        self.assertEqual({row[0]for row in new['events'][0x40d]['translated']},added|{62742})
        self.assertEqual(len(records(new)),443)

    def test_equipment_and_choices(self):
        self.assertEqual(o.palace.verify(),self.report()['palace'])
        self.assertEqual(oregano_checks.bedroom(),self.report()['bedroom'])

    def test_town_controls(self):
        old,new=map(fennel_input.town,(o.parent.read(),o.read()))
        self.assertEqual(new,{**old,**o.palace.scene.town()})
        self.assertNotIn(11790,old)
        self.assertEqual([new[i]for i in range(11789,11794)],[None,8,8,8,8])
        self.assertEqual(town.verify(),self.report()['town'])

    def test_snapshot_guard(self):
        a,b=bytearray(131072),bytearray(131072)
        a[0x161:0x16f]=town.SCRATCH[0]
        a[0xd502:0xd506]=bytes.fromhex('c21f0220')
        b[0xd502:0xd506]=bytes.fromhex('021f421f')
        town.snapshot(bytes(a),bytes(b))
        for index in [0x160,0x161,0x16e,0x16f,0x1930,0xd503,0xf300]:
            copy=b.copy()
            copy[index]^=1
            with self.subTest(index=hex(index)),self.assertRaises(ValueError):
                town.snapshot(bytes(a),bytes(copy))

    def test_validation(self):
        data=self.report()
        preview.validate(data)
        for section,key,value in [('palace','gear',3),('palace','cases',{}),('palace','marks',318),
                                  ('sources','records',444),('sources','scripts',147),('wallet','snapshots',89),
                                  ('spells','distinct',41),('batteries','imports',23)]:
            bad=deepcopy(data)
            bad[section][key]=value
            with self.subTest(section=section,key=key),self.assertRaises(ValueError):
                preview.validate(bad)

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        for folder in (o.FINAL,o.FINAL/'spells',o.palace.ROOT,o.r.WORK/'story-map/oregano'):
            urls=set()
            Links().feed((folder/'index.html').read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((folder/unquote(parts.path)).is_file(),(folder,url))
