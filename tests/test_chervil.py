"""Myules integration, guarded staging and previously released standard pair."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote,urlsplit
from tools import chervil as c, chervil_checks as checks, chervil_preview as preview
from tools import juniper_journal as standard, latest, chervil_progress


class Chervil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((c.FINAL/'results.json').read_text())

    def compare(self,key,actual):
        self.assertEqual(json.loads(json.dumps(actual)),self.report[key])

    def test_composition(self):
        self.assertEqual(c.images(),{key:c.read(key)for key in c.HASHES})
        self.assertEqual(c.read(),preview.TARGET.read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong Chervil image'):
            preview.stage(c.read('story'),self.report)
        with TemporaryDirectory()as folder:
            dest=Path(folder)/'preserve.sfc'
            dest.write_bytes(b'existing')
            with patch.object(preview,'TARGET',dest),self.assertRaisesRegex(ValueError,'differs'):
                preview.stage(c.read(),self.report)
            self.assertEqual(dest.read_bytes(),b'existing')

    def test_standard(self):
        rom=(latest.DEST/standard.ROM).read_bytes()
        ips=(latest.DEST/standard.IPS).read_bytes()
        self.assertEqual(c.r.sha(rom),standard.SHA)
        self.assertEqual(c.r.sha(ips),standard.PATCH)
        self.assertEqual(latest.apply(c.r.rom_bytes(),ips),rom)

    def test_members(self):
        for name,proof in checks.dismissals().items():
            self.compare(name,proof)
        self.compare('pub',checks.chervil_counter.verify())

    def test_movie(self):
        self.compare('movies',checks.movies())
        self.assertEqual(self.report['movies'],dict(robin=134,minstrel=101,repeat=39))

    def test_quest(self):
        self.compare('inn',checks.overnight())
        self.compare('cage',checks.cage())

    def test_combat(self):
        self.compare('battle',checks.battle())
        self.compare('squall',checks.t.prior.squall(build=c))
        self.compare('forest',checks.forest())

    def test_ledger(self):
        totals,routes=chervil_progress.counts('chervil')
        self.assertEqual(totals,(470,160,91,154))
        self.assertEqual(routes['katarina'],(46,81))
        self.compare('routing',checks.tables())

    def test_incomplete(self):
        preview.validate(self.report)
        for keys in (('cage','cases','Monika','markers'),('cage','edges','Julian','first_press',1),
                     ('members','cases','natural','party'),('replies','cases','robin','pictures'),
                     ('pub','presses'),('movies','minstrel'),('movies','robin'),('movies','repeat'),
                     ('inn','ordinary_files'),('battle','cpu'),('battle','notices'),('squall','logs'),
                     ('safety','saves','reloads'),('forest','slots'),('forest','snapshots'),
                     ('sources','both'),('sources','records'),('sources','scripts')):
            altered=deepcopy(self.report)
            d=altered
            for key in keys[:-1]:
                d=d[key]
            d[keys[-1]]-=1
            with self.subTest(keys=keys),self.assertRaises(ValueError):
                preview.validate(altered)

    def test_links(self):
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                urls.update(v for k,v in attrs if k in ('href','src'))
        pages=[c.ROOT/'progress.html',*(d/'index.html'for d in (c.FINAL,c.FINAL/'spells',
               c.ROOT/'show',c.ROOT/'battle',c.r.WORK/'story-map/chervil'))]
        for file in pages:
            urls=set()
            html=file.read_text()
            Links().feed(html)
            self.assertTrue(urls)
            for url in urls:
                parts=urlsplit(url)
                if parts.path and not parts.scheme:
                    self.assertTrue((file.parent/unquote(parts.path)).is_file(),(file,url))
                elif not parts.path and parts.fragment:
                    self.assertIn(f'id="{parts.fragment}"',html)
