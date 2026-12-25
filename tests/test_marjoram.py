"""Marjoram integration tests, including exact negative save and visual cases."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from PIL import Image
from tools import marjoram_preview as preview,marjoram_hall as hall,savegame

m,root=preview.f,preview.root
tracker=m.r.WORK/'story-map/marjoram'


class MarjoramTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((root/'results.json').read_text())

    def test_images(self):
        builds=m.images()
        self.assertEqual({k:m.r.sha(v)for k,v in builds.items()},m.DIGESTS)
        self.assertEqual(builds['test'],preview.TARGET.read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Marjoram image'):
            preview.stage(builds['story'],self.data)
        with TemporaryDirectory() as tmp:
            target=Path(tmp)/'test.sfc'
            target.write_bytes(b'existing')
            with patch.object(preview,'TARGET',target),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(builds['test'],self.data)
            self.assertEqual(target.read_bytes(),b'existing')

    def test_steam(self):
        base=m.f.read()
        with self.assertRaisesRegex(ValueError,'Steam mismatch'):
            m.event(base,pages={**m.PAGES,62342:(('Chancellor!',),)})
        with self.assertRaisesRegex(ValueError,'Door too wide'):
            m.event(base,pages={**m.PAGES,62342:((' '.join(m.PAGES[62342][0]),),)})
        for pc in (m.door.LO,m.SLOT,m.MASK,m.START,0x67a400):
            altered=bytearray(base)
            altered[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                m.event(altered)

    def test_markers(self):
        info=m.event(m.f.read())
        image=m.read()
        bits=image[m.MASK:m.MASK+(m.END-m.START)//8]
        self.assertEqual([m.START+8*i+j for i,byte in enumerate(bits)for j in range(8)if byte&(1<<j)],info['marks'])
        self.assertEqual((len(info['marks']),len(info['waits']),len(info['calls'])),(93,6,1))
        self.assertEqual(info['events'],{0x400:(m.START,0x53c2e2)})
        self.assertEqual(preview.suite.marjoram_route.verify(),self.data['door'])

    def test_hall(self):
        self.assertEqual(hall.verify(),self.data['hall'])
        folder=hall.ROOT/'snes9x'
        game=json.loads((folder/'new/core.json').read_text())
        savegame.verify_state(game,'snes9x','english','load',door=True)
        with self.assertRaises(ValueError):
            savegame.verify_state(game,'snes9x','english','load')
        game['state']['1450']['active']=1
        with self.assertRaises(ValueError):
            savegame.verify_state(game,'snes9x','english','load',door=True)
        with TemporaryDirectory()as tmp, Image.open(folder/'new/hall.png')as shot:
            other=Path(tmp)/'test.png'
            shot=shot.convert('RGB')
            shot.putpixel((100,100),(1,2,3))
            shot.save(other)
            with self.assertRaisesRegex(ValueError,'Non-torch'):
                hall.torches(folder/'old/hall.png',other,other)
            with self.assertRaisesRegex(ValueError,'phase'):
                hall.torches(folder/'old/hall.png',other,folder/'phase/hall.png')

    def test_validation(self):
        preview.validate(self.data)
        for section,key,value in [('sources','records',428),('door','reader',{}),('hall','bsnes',187),
                                  ('bedroom','cases',{}),('knee','trial',m.f.SHA),('batteries','imports',23),
                                  ('wallet','snapshots',89),('spells','distinct',41)]:
            with self.subTest(section=section,key=key),self.assertRaises(ValueError):
                bad=deepcopy(self.data)
                bad[section][key]=value
                preview.validate(bad)

    def test_ledger(self):
        data=json.loads((tracker/'records.json').read_text())
        self.assertEqual(data['sha256'],m.SHA)
        self.assertEqual(data['stats'],self.data['sources'])
        old=json.loads((tracker.parent/'fennel/records.json').read_text())
        def ids(result):
            return {row[0]for scene in result['events']for row in scene['translated']}
        self.assertEqual(ids(data),ids(old)|set(m.PAGES))
        self.assertEqual(ids(data)-ids(old),set(m.PAGES))
        self.assertEqual(data['events'][0x400]['seen'],{'katarina':8243})

    def test_reports(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        pages=[p/'index.html'for p in (root,root/'door',root/'spells',m.r.WORK/'marjoram-knee/joined',tracker)]
        for page in pages+[m.ROOT/'progress.html']:
            folder=page.parent
            urls=set()
            Links().feed(page.read_text())
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((folder/unquote(parts.path)).is_file(),(folder,url))
