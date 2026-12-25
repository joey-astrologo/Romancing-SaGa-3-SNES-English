"""Integration constraints for the Myules recruitment and port build."""
import json
from html.parser import HTMLParser
from unittest import TestCase
from urllib.parse import unquote,urlsplit

from tools import redwood_preview as p, story_map, chestnut_spells, juniper_journal

w=p.w


class Redwood(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary=json.loads((w.ROOT/'results.json').read_text())

    def test_controls_and_private_rom(self):
        files=w.checked()
        self.assertEqual(files['test'],p.TARGET.read_bytes())
        self.assertEqual(len(files['test']),8*1024**2)
        self.assertEqual(files['test'],w.yew.join(files['no-kick'],(w.h.FINAL/'test.sfc').read_bytes(),
                         w.kick.edits((w.h.FINAL/'test.sfc').read_bytes())))
        with self.assertRaisesRegex(ValueError,'parent'):
            w.images(files['no-ferry'])
        with self.assertRaisesRegex(ValueError,'Unexpected Redwood image'):
            p.stage(files['no-kick'],self.summary)

    def test_ledger(self):
        self.assertEqual(len(w.ledger()),33)
        self.assertNotIn(57959,w.ledger())
        self.assertEqual(len(set(w.ledger().values())),24)
        data=json.loads((story_map.ROOT/'redwood/records.json').read_text())
        self.assertEqual(data['sha256'],w.SHA)
        self.assertEqual(data['stats'],self.summary['sources'])
        self.assertEqual(data['events'][0x4c2]['seen'],dict(katarina=23101))
        for event in (0x4c5,0x4c6,0x8d0,0x8e3):
            self.assertFalse(data['events'][event]['seen'])
        for n,event in w.ledger().items():
            self.assertIn(n,[row[0]for row in data['events'][event]['translated']])
        with self.assertRaisesRegex(ValueError,'Assisted'):
            story_map.visits(w.ROOT/'routes',w.ROOT/'extra',w.SHA,(),
                             town=[w.ROOT/'ferry/edit/thomas/field.tsv'])

    def test_markers(self):
        info=w.scenes(w.h.myules.first.SOURCE.read_bytes())
        self.assertEqual((len(info['marks']),len(info['events'])),(606,37))
        self.assertEqual(w.contact.third.p.x.markers((w.ROOT/'test.sfc').read_bytes()),info['bits'])
        self.assertEqual(w.pub(),45)

    def test_incomplete_reports(self):
        p.validate(self.summary)
        for section,key in [('batteries','imports'),('margins','centered'),('palace','pictures'),
                            ('spells','distinct'),('spells','shifts'),('sources','observed')]:
            with self.subTest(section=section,key=key),self.assertRaisesRegex(ValueError,'Incomplete Redwood'):
                p.validate(dict(self.summary,**{section:{**self.summary[section],key:0}}))

    def test_threshold_and_timing(self):
        report=chestnut_spells.verify(w.ROOT/'spells',candidate=w.SHA)
        self.assertEqual(report['brightness'],chestnut_spells.PHASES[w.h.BALANCED])
        self.assertEqual(report['summary'],self.summary['spells'])
        from tools import hemlock_preview
        self.assertEqual(hemlock_preview.margins(report),dict(centered=14,preserved=28))

    def test_report_links(self):
        paths=[]
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                for key,value in attrs:
                    if key in ('href','src') and not urlsplit(value).scheme and urlsplit(value).path:
                        paths.append(self.folder/unquote(urlsplit(value).path))
        for folder in (w.ROOT,w.ROOT/'ferry',w.ROOT/'kick',w.ROOT/'kick-boss',w.ROOT/'spells',
                       w.ROOT.parent/'skills',p.myules_persistence.ROOT,w.names.ROOT,story_map.ROOT/'redwood'):
            parser=Links()
            parser.folder=folder
            parser.feed((folder/'index.html').read_text())
        self.assertGreater(len(paths),300)
        for path in paths:
            self.assertTrue(path.is_file(),str(path))

    def test_standard_preview_is_separate(self):
        j=juniper_journal
        self.assertEqual(w.r.sha((j.latest.DEST/j.ROM).read_bytes()),j.SHA)
        self.assertNotEqual(j.SHA,w.SHA)
