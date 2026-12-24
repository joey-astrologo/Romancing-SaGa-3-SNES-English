"""Spruce integration, actor tile boundaries and independent EF script lookup."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import battle_brook, brook_storage, enemy_spruce, latest, linden_build
from tools import regression as r, spruce_build, spruce_cases, spruce_expansion as x, spruce_preview, storage


class Spruce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=linden_build.build()
        cls.trial=spruce_build.build(cls.parent)
        cls.cart,cls.spans,cls.moved=x.relocate(cls.trial)

    def test_cartridge(self):
        _,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),x.LAYOUT.parent)
        self.assertEqual(len(image),0x400000)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual((report["passages"],len(events),len(markers)),(118,53,1626))
        self.assertIn((0x854,0x2f8800,0x2f88b7),events)
        self.assertEqual(sum(size for _,size in report["script_gaps"]),2600)
        with self.assertRaisesRegex(ValueError,"Expected Linden"):
            spruce_build.build(self.trial)

    def test_patch_and_save(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(latest,"DEST",Path(folder)):
            save=(Path(folder)/spruce_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"keep")
            spruce_preview.publish(self.trial)
            data=(Path(folder)/spruce_preview.IPS).read_bytes()
            self.assertEqual(r.sha(data),"8b2aa3978b959dae1e19d63df67b894ce1d9f2dbdd75bb103292d6dbf01bdb11")
            self.assertEqual(latest.apply(self.trial[0],data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"keep")

    def test_protected_data(self):
        for start,end in storage.BATTLE_TABLES:
            self.assertEqual(self.trial[1][start:end],self.trial[0][start:end])
        for pos,reason in ((0x3ff760,"startup"),(0x3ddfa0,"startup"),(0x23ffc0,"startup"),
                           (0x2f8872,"overflow script")):
            image=bytearray(self.trial[1])
            image[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,reason):
                brook_storage.verify(Path("."),self.parent,(None,image,*self.trial[2:]),brook_storage.LINDEN)

    def test_reject_tampered_actor_path(self):
        for pos in (0x2c96f,0x3eaada,0x3d1200,0x3d0b80,enemy_spruce.target_grove.DATA,
                    enemy_spruce.enemy_willow.CODE,*(a+s-1 for a,s in enemy_spruce.SEGMENTS)):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                image=bytearray(self.parent[1])
                image[pos]^=1
                enemy_spruce.edits(image)

    def test_actor_rows(self):
        before=bytes(range(256))*56
        for _,name,_,_,_,addr,*_ in spruce_cases.ATTACKERS:
            expected=bytearray(before)
            ink=battle_brook.tiles(name,2,False)
            for row in (0,1):
                offset=addr-0x8200+512*row
                expected[offset:offset+16]=bytes.fromhex("005500aa")*4
                start=len(ink)//2*row+16
                expected[offset+16:offset+80]=ink[start:start+64]
            self.assertEqual(spruce_cases.translated(before,0x8200,addr,name),expected)
            with self.assertRaisesRegex(ValueError,"Truncated"):
                spruce_cases.translated(before[:offset+79],0x8200,addr,name)

    def test_actor_clocks(self):
        with tempfile.TemporaryDirectory() as temp:
            a,b=Path(temp)/"before",Path(temp)/"after"
            a.mkdir()
            b.mkdir()
            (a/"draw").write_text("10980 Faye 300\n")
            for row in ("10981 Faye 300","10980 Lobo 300","10980 Faye 332","10980 Faye 268",""):
                (b/"draw").write_text(row)
                with self.subTest(row=row),self.assertRaises(ValueError):
                    spruce_cases.clocks(a,b,"draw",1,32)
            (b/"draw").write_text("10980 Faye 288\n")
            self.assertEqual(spruce_cases.clocks(a,b,"draw",1,32)[1],[-12])

    def test_separate_overflow(self):
        self.assertEqual(r.sha(self.cart),"d507c51a61faebcd18115748b709a9055b0487214897b07863114ee3fce03f42")
        self.assertEqual((len(self.spans),sum(b-a for a,b in self.spans.values()),len(self.moved)),
                         (47,24364,1551))
        self.assertNotIn(0x854,self.spans)
        self.assertEqual(self.cart[0x2f8800:0x2f8e00],self.trial[1][0x2f8800:0x2f8e00])
        extra={i for i in self.trial[5] if 0xef8800<i<=0xef8e00}
        self.assertEqual(len(extra),11)
        self.assertFalse(extra & self.moved)
        self.assertNotIn(0xef8872,extra)
        with self.assertRaisesRegex(ValueError,"marker manifest"):
            x.relocate((*self.trial[:5],set(self.trial[5])|{0xef8872}))

    def test_reject_alias_and_reentry(self):
        for address,error in ((x.camp_next.CODE+8,"Bank 43"),(x.event_bank.CODE+101,"EF-only"),
                              (0x2f8800,"alias"),(0x215b40,"alias"),(0x438800,"mirrors")):
            image=bytearray(self.cart)
            image[address]^=1
            with self.subTest(pos=hex(address)),self.assertRaisesRegex(ValueError,error):
                x.exp.check_layout(self.trial[1],image,x.LAYOUT)

    def test_separate_hardware_image(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(r,"WORK",Path(folder)):
            digest=r.sha(self.cart)
            with self.assertRaisesRegex(ValueError,"Wrong ExHiROM"):
                spruce_preview.hardware_test(self.trial,x.LAYOUT.parent)
            self.assertFalse(list(Path(folder).iterdir()))
            target=spruce_preview.hardware_test(self.trial,digest)
            self.assertEqual(target.read_bytes(),self.cart)
            self.assertNotEqual(target.name,spruce_preview.ROM)
            save=target.with_suffix(".srm")
            save.write_bytes(b"keep")
            target.write_bytes(b"different")
            with self.assertRaisesRegex(ValueError,"Different hardware file"):
                spruce_preview.hardware_test(self.trial,digest)
            self.assertEqual(target.read_bytes(),b"different")
            self.assertEqual(save.read_bytes(),b"keep")

    def test_script_ledger(self):
        from tools import script_progress as review
        lines=review.translated(self.trial)
        self.assertEqual(len(lines),118)
        self.assertEqual(lines[61108],0x852)
        self.assertEqual(lines[61311],0x854)
        self.assertNotIn(61327,lines)
        with review.closing(review.sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            rows=list(review.review(db,lines))
            with self.assertRaisesRegex(ValueError,"disagree"):
                list(review.review(db,{61311:0x853}))
        self.assertEqual(review.Counter(item[0] for item in rows),
                         {"Included":118,"Supported lead":446,"Check context":1114,"Other source":3844})
        self.assertEqual(len(rows),len({row[1] for row in rows}))

    def test_markup_in_source(self):
        from tools import script_progress as review
        row=("Included",100,0x854,None,"<test>","text","unique_candidate","","A&B","</script>")
        page=review.render([row],"Test",dict(passages=1,events=1,matrix=dict(routes=1,markers=2)))
        for text in ("A&amp;B","&lt;/script&gt;","&lt;test&gt;"):
            self.assertIn(text,page)
        self.assertEqual(page.count("</script>"),1)
