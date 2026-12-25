"""Integration, negative and report checks for the private Fennel trial."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from tools import fennel_preview as preview, fennel_input, fennel_town, fennel_spells, fennel_wide

f,root=preview.f,preview.root
tracker=f.r.WORK/'story-map/fennel'


class FennelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((root/'results.json').read_text())

    def test_images(self):
        builds=f.images()
        self.assertEqual({k:f.r.sha(v)for k,v in builds.items()},f.DIGESTS)
        self.assertTrue(all(v==f.read(k)for k,v in builds.items()))
        self.assertEqual(builds['test'],preview.TARGET.read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Fennel image'):
            preview.stage(builds['no_mastery'],self.data)
        with TemporaryDirectory()as tmp:
            target=Path(tmp)/'test.sfc'
            target.write_bytes(b'existing')
            with patch.object(preview,'TARGET',target),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(builds['test'],self.data)
            self.assertEqual(target.read_bytes(),b'existing')

    def test_steam_and_space(self):
        original=f.d.read()
        p=f.palace
        for pc in (p.LO,p.SLOT,p.START,0x67c210,0x5d3009,0x3d1480+6*8):
            data=bytearray(original)
            data[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                p.guard(data)
        with self.assertRaisesRegex(ValueError,'Steam mismatch'):
            p.event(original,pages={**p.PAGES,58609:(('Katarina!',),)})
        with self.assertRaisesRegex(ValueError,'Missing lines'):
            p.event(original,pages=dict(list(p.PAGES.items())[:-1]))
        changes=p.event(original)
        bitmap=dict(changes['edits'])[0x67a600]
        self.assertEqual(changes['marks'],[p.START+8*i+j for i,b in enumerate(bitmap)
                                           for j in range(8)if b&(1<<j)])

    def test_controller(self):
        self.assertEqual(fennel_input.presses(f.d.read()),{})
        self.assertEqual(fennel_input.town(f.d.read()),{})
        image=f.read()
        for offset,tick in ((600,5686),(510,5687)):
            taps=fennel_input.presses(image,'monika',offset)
            self.assertEqual([taps[offset+tick+i] for i in range(-1,5)],[None,8,8,8,8,None])
            self.assertEqual(taps[6419+offset],8)
        town=fennel_input.town(image)
        self.assertEqual([k for k,v in sorted(town.items())if v and k>=7360],
                         [k+i for k in (7377,7603,7647)for i in range(4)])
        self.assertEqual(fennel_town.palette(),25299)
        self.assertEqual(fennel_wide.verify(root/fennel_wide.ROUTE),set(fennel_wide.FILE_HASHES))

    def test_validation(self):
        preview.validate(self.data)
        for section,key,value in [('journey','frames',0),('sources','records',412),('guest','controller',0),
                                  ('bedroom','cases',{}),('rows','rows',12),('mastery','trial',f.d.SHA),
                                  ('batteries','imports',23),('wallet','snapshots',89),('spells','distinct',41)]:
            with self.subTest(section=section,key=key),self.assertRaises(ValueError):
                bad=deepcopy(self.data)
                bad[section][key]=value
                preview.validate(bad)

    def test_ledger(self):
        data=json.loads((tracker/'records.json').read_text())
        self.assertEqual(data['sha256'],f.SHA)
        self.assertEqual(data['stats'],self.data['sources'])
        old=json.loads((tracker.parent/'dill/records.json').read_text())
        def ids(result):
            return {row[0]for scene in result['events']for row in scene['translated']}
        self.assertEqual(ids(data),ids(old)|set(f.palace.PAGES))
        self.assertEqual(ids(data)-ids(old),set(f.palace.PAGES))
        room=data['events'][0x842]
        self.assertEqual([r[0]for r in room['translated']],list(f.palace.PAGES))
        self.assertEqual(room['seen'],{'monika':4703,'katarina':4103})

    def test_spell_evidence(self):
        report=fennel_spells.verify()
        self.assertEqual(report['summary'],self.data['spells'])
        diffs=report['dill_changes']
        shifts=[r for k,rows in diffs.items() if k.endswith('/light.tsv') for r in rows]
        self.assertEqual((len(shifts),max(abs(x-y)for _,_,x,y in shifts)),(28,32))
        with TemporaryDirectory()as tmp:
            a,b=Path(tmp)/'a',Path(tmp)/'b'
            for name,left,right in [('dp-C23813.bin',bytes(256),bytes(255)+b'x'),
                                     ('slots.tsv',b'1 C23813 2000 100',b'1 C23813 2001 103'),
                                     ('light.tsv',b'1 002100 80 225 23 0',b'2 002100 80 225 26 0')]:
                a.write_bytes(left)
                b.write_bytes(right)
                with self.subTest(name=name),self.assertRaises(ValueError):
                    fennel_spells.difference(a,b,name)

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        pages=[p/'index.html'for p in (root,root/'bedroom',root/'rows',root/'mastery',root/'spells',tracker)]
        for page in pages+[root.parent/'progress.html']:
            urls=set()
            Links().feed(page.read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((page.parent/unquote(parts.path)).is_file(),(page,url))

    def test_routing(self):
        self.assertEqual(preview.suite.probes(),self.data['routing'])
