import json
import re
import unittest
from unittest.mock import patch
from tools import blackberry as b, field_matches, field_triggers, story_images


class Blackberry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = b.base.read()
        cls.cart = b.build(cls.before)
        cls.data = json.loads((b.ROOT/'verified.json').read_text())
        cls.commands = {}
        field_matches.scan.scan(cls.cart,commands=cls.commands)

    def test_join(self):
        proof = b.checkpoint.verify(self.before,b.base.SHA,b.changes(self.before),self.cart,b.SHA)
        self.assertEqual(proof,self.data['build'])
        self.assertEqual(proof['patch'],'4b33e268d5eea9008bfbb3d0baf9805f8e1068038dc25bd30b6766b03ca5b7df')
        self.assertEqual(self.data['branches']['scan'],dict(selected=1274,candidates=70179,marked=68201))
        self.assertEqual(self.data['triggers']['literal'],[])
        self.assertEqual(self.data['scope']['speakers']['marks'],312)

    def test_private_pair(self):
        patch = b.checkpoint.patch
        path = patch.latest.DEST/'RS3-JP-v1.1-to-English-Blackberry-ExHiROM.ips'
        ips = path.read_bytes()
        self.assertEqual(self.data['cartridge'],self.data['build'])
        self.assertEqual(b.r.sha(ips),self.data['cartridge']['patch'])
        self.assertEqual(story_images.BLACKBERRY.read(),self.cart)
        self.assertEqual(patch.apply(b.r.rom_bytes(),ips),self.cart)

    def test_queued_destinations(self):
        self.assertEqual(field_triggers.indirect(self.cart,self.commands),
            dict(random_sites=10,random_targets=28,random_text=25,menu_tables=5,queued_words=17))
        spans = field_matches.scan.spans(self.cart)
        for event,offset in ((0x001,9),(0x478,0x133),(0x4f6,0x123),(0xbfb,0x68)):
            with self.subTest(event=event):
                changed = bytearray(self.cart)
                changed[field_matches.scan.offset(spans[event][0])+offset] ^= 1
                with self.assertRaisesRegex(ValueError,'Changed indirect routing'):
                    field_triggers.indirect(changed,self.commands)

    def test_menu(self):
        choices = field_matches.choices(self.cart,self.commands)
        self.assertEqual(choices,self.data['choices'])
        self.assertEqual((choices['original'],choices['trial'],choices['direct']),(556,0,513))
        changed = bytearray(self.cart)
        changed[0x3b9798] ^= 1
        with self.assertRaisesRegex(ValueError,'Zweig menu call'):
            field_matches.choices(changed,self.commands)

    def test_native_glyph_ranges(self):
        counts = self.data['native']
        self.assertEqual(len(counts),10)
        self.assertEqual(sum(x['glyphs'] for x in counts.values()),543)
        self.assertEqual(counts['5CC'],dict(glyphs=189,regions=6))
        # A self-consistent skip can still leave the first source glyph exposed.
        key = 0x7ac
        a,z = b.story.duke.SITES[key]
        changed = bytearray(self.cart)
        changed[a] = self.before[a]
        changed[a+1:a+3] = bytes((0x4e,z-a-5))
        with patch.dict(b.story.duke.SITES,{key:(a+1,z)}):
            with self.assertRaisesRegex(ValueError,'Uncovered source glyph 5CC at 3B9757'):
                b.native_ranges(changed,{0x5cc})

    def test_outcomes(self):
        result = b.story.duke_check.verify(self.cart,parent=b.base,bank=b.story.BANK)
        self.assertEqual(json.loads(json.dumps(result)),self.data['tournament'])
        self.assertEqual(b.diagnostic(self.before,self.cart),4368)
        self.assertEqual(b.dreams(self.before,self.cart),dict(pairs=8,ticks=21844,panels=24,marks=62))

    def test_gallery(self):
        html = (b.ROOT/'index.html').read_text()
        links = re.findall(r'(?:href|src)="([^"]+)"',html)
        self.assertEqual(html.count('<section>'),21)
        self.assertGreaterEqual(len(links),47)
        for path in links:
            self.assertTrue((b.ROOT/path).is_file(),path)
