import json
from html.parser import HTMLParser
from unittest import TestCase

from tools import clove_preview as preview, clove_impale, clove_forest

suite=preview.suite
c,r,root=suite.c,suite.r,suite.ROOT


class CloveCase(TestCase):
    def test_rebuild(self):
        files=c.restored()
        self.assertEqual({k:r.sha(v) for k,v in files.items()},c.FINAL_DIGESTS)
        self.assertTrue(all(v==c.read(k,root) for k,v in files.items()))
        self.assertEqual(preview.TARGET.read_bytes(),files['test'])
        self.assertEqual(files['no-battle'],c.read('no-battle'))

    def test_forest(self):
        self.assertEqual(clove_forest.verify(),dict(memory=19466,rng=41226,money=45755))
        self.assertEqual(clove_impale.peck(),dict(valid=27,confirm=27))
        with self.assertRaises(ValueError):
            clove_impale.snow(c.read(root=root))
        for pc in (0x3a5e5b,0x5e6c10,0x5ea070,0x5eace6):
            bad=bytearray(c.read())
            bad[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                clove_impale.edits(bytes(bad))

    def test_lighting(self):
        spells=suite.prior.prev.spells
        data=spells.verify(root/'spells',candidate=suite.SHA)
        self.assertEqual(data['brightness'],spells.PHASES[suite.n.c.REPAIR])
        prior=suite.n.c.FIXED/'spells'
        def lights(path):
            return {f.relative_to(path):r.sha(f.read_bytes()) for f in path.rglob('light.tsv')}
        before=lights(prior)
        self.assertTrue(before)
        self.assertEqual(before,lights(root/'spells'))

    def test_tracker(self):
        data=json.loads((r.WORK/'story-map/clove/records.json').read_text())
        self.assertEqual(data['sha256'],suite.SHA)
        self.assertEqual(data['stats']['routes']['thomas'],64)
        event=data['events'][0x531]
        self.assertEqual((event['event'],event['start'],event['limit']),('531','534CC0','534FE2'))
        self.assertEqual(event['seen'],dict(thomas=133823))
        self.assertEqual([x[0] for x in event['translated']],[65575,65586,65600,65624])
        self.assertEqual(len(suite.doors()['pauses']),17)

    def test_shops(self):
        trial=c.read(root=root)
        base=c.read('no-shop',root)
        result=c.shop.verify(root/'shop',base,trial,source=c.n.read())
        self.assertEqual(sum(x['fields'] for x in result.values()),60)
        with self.assertRaisesRegex(ValueError,'Changed shop overlay'):
            c.shop.verify(root/'shop',base,c.read('no-door',root),source=c.n.read())
        wrong=bytearray(base)
        wrong[0x56bc3]^=1
        with self.assertRaisesRegex(ValueError,'Collision'):
            c.shop.verify(root/'shop',wrong,trial,source=c.n.read())

    def test_guard(self):
        result=json.loads((root/'results.json').read_text())
        preview.validate(result)
        with self.assertRaisesRegex(ValueError,'Unexpected Clove'):
            preview.stage(c.read(),result)
        for mutation in (dict(sha256=c.SHA),dict(thomas=dict(result['thomas'],aurums=2619)),
                         dict(shop={}),dict(peck={}),dict(comparison=dict(first_change=19466)),
                         dict(sources=dict(result['sources'],observed=131))):
            with self.assertRaises(ValueError):
                preview.validate(dict(result,**mutation))

    def test_review_links(self):
        paths=[]
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                paths.extend(value for key,value in attrs if key in ('src','href'))
        Links().feed((root/'index.html').read_text())
        self.assertIn('results.json',paths)
        self.assertIn('shop/index.html',paths)
        for path in set(paths):
            self.assertTrue((root/path).is_file(),path)
