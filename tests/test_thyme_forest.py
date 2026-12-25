from unittest import TestCase, skipUnless

from tools import thyme_forest as study


@skipUnless((study.ORIGINAL/'forest/7/image.sha256').is_file(),'Requires original Thyme forest controls')
class ForestTiming(TestCase):
    def test_independent_images(self):
        images={**study.controls(),**study.halves(),'low':study.low_hook()}
        self.assertEqual({k:study.r.sha(v)for k,v in images.items()},study.PINS)
        source=study.b.read()
        low=images['low']
        self.assertEqual(source[0x3a5e1c:0x3a5e20],bytes.fromhex('5cdaaafe'))
        self.assertEqual(low[0x3a5e1c:0x3a5e20],bytes.fromhex('5c00db5e'))
        self.assertEqual(low[0xffe0:0x3a5e1c],source[0xffe0:0x3a5e1c])
        self.assertEqual(low[0x3a5e20:0x40ffdc],source[0x3a5e20:0x40ffdc])
        self.assertEqual(low[0x40ffe0:0x5edb00],source[0x40ffe0:0x5edb00])

    def test_reject_drift(self):
        old=study.f.record(study.b.FINAL/'forest/1',study.b.SHA,1)
        buf=bytearray(study.f.record(study.ORIGINAL/'forest/1',study.INITIAL,1))
        for frame,offset in [(10340,0x514),(13999,0x47),(13633,0x319),(13514,0x30d),
                             (14000,0x30d),(13939,0xad0),(13940,0xad0),(14617,0xad5)]:
            index=(frame-study.game.FIRST)*study.f.S+offset
            buf[index]^=1
            with self.subTest(frame=frame),self.assertRaises(ValueError):
                study.compare(old,buf,1)
            buf[index]^=1

    @skipUnless((study.ROOT/'low/5/image.sha256').is_file(),'Requires private split-hook replays')
    def test_diagnostic(self):
        rows=study.forest()
        self.assertEqual(len(rows),8)
        self.assertEqual([row['item']for row in rows if row['clock_lead']],[1])
        self.assertEqual([row['item']for row in rows if row['reload']],[1,2,6])
        self.assertEqual([row['trial']['transition'] for row in rows],
                         [None,15449,15529,14850,None,14718,15014,None])

    def test_menu_exits(self):
        rows=study.exits()
        self.assertEqual([sum(report[k]for report in rows.values())
                          for k in ('pairs','earlier','later','same','neither')],[360,132,108,59,61])

    @skipUnless((study.ROOT/'aligned/forest/7/image.sha256').is_file(),'Requires aligned item replay')
    def test_aligned(self):
        self.assertEqual(study.aligned(),8)

    @skipUnless((study.t.ALIGNED/'exits/6/thyme-aligned/schedule.json').is_file() and
                (study.ROOT/'aligned/forest/7/image.sha256').is_file(),'Requires aligned menu delays')
    def test_aligned_exits(self):
        rows=study.aligned_exits()
        self.assertEqual([sum(report[k]for report in rows.values())
                          for k in ('pairs','earlier','later','same','neither')],[360,0,0,286,74])
