import sqlite3
import unittest
from contextlib import closing
from tools import persimmon_scene as u, persimmon as b, residents_check, town_choices, cartridge_audit


class PalaceSummons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.after=u.build(cls.before)

    def test_source_and_resume(self):
        with closing(sqlite3.connect((u.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            line,=u.LINES[0xb70]
            ja,en=db.execute('select ja,en from messages where line=?',(line,)).fetchone()
            name,raw=db.execute("select unity_en,raw from slots where category='characters' and slot=0").fetchone()
        self.assertEqual(raw,self.before[0x3d1480:0x3d1488])
        self.assertEqual(ja,'次、\n[*NPCname $00]を呼べ！⏸')
        self.assertEqual(en.replace('[*NPCname $00]',name),u.SUMMON+'⏸')
        for caller,offset in [(0xb60,130),(0xb61,159)]:
            a,_=residents_check.bounds(self.after,caller)
            self.assertEqual(self.after[a+offset:a+offset+2],b'\x0b\x70')
        a,b=residents_check.bounds(self.after,0xb70)
        self.assertEqual(self.after[b-29:b],self.before[0x3cd817:0x3cd834])
        self.assertEqual(self.after[b-29],0x2c)

    def test_gallery_and_campaign(self):
        _,_,pairs,_,data=b.review(self.after)
        self.assertEqual(len(pairs),8)
        self.assertTrue(all(a.is_file() and z.is_file()for _,a,z in pairs))
        self.assertEqual((data['samples'],data['pictures'],data['pixels']),(35770,35,3885))
        self.assertEqual(data['battle'],'25ad772731b57907eff784bbda7fac3d8c63432967bb3e93a37b053f5a63f1ec')

    def test_report_destination(self):
        archive,_=town_choices.archive()
        self.assertTrue(archive[0x977]['empty'])
        self.assertFalse(any(0x977 in args for row in archive for op,args,_ in row.get('ops',())
                             if op in (-1,-2,0x30)))
        self.assertEqual(self.after[0x3c327d:0x3c3286].hex(),'2f085c0aad09772e2e')
        self.assertEqual(self.after[0x3c31d8:0x3c3282],self.before[0x3c31d8:0x3c3282])
        self.assertEqual(self.after[0x3c3284:0x3c32c7],self.before[0x3c3284:0x3c32c7])
        self.assertEqual(self.after[0x3a5ad6],2)
        self.assertEqual(self.after[0x2de580:0x2de5c0],bytes(64))
        self.assertEqual(self.after[0x532000:0x532467],self.before[0x532000:0x532467])

    def test_markers_and_width(self):
        a,z=residents_check.bounds(self.after,0x977)
        self.assertEqual((a,z),(0x6150d0,0x6151dd))
        rows=u.report()
        self.assertEqual(len(rows.marks),53)
        self.assertEqual(self.after[a:z+1],rows.data+b'\0')
        survey=cartridge_audit.survey(self.after)['61']
        self.assertEqual(survey['occupied']['977'],[a,z])
        bits=cartridge_audit.marker_set(0x610000,self.after[0x4c4d40:0x4c5840])
        self.assertEqual({x-a for x in bits if a<=x<=z},set(rows.marks))

    def test_reject_changed_menu(self):
        bad=bytearray(self.before)
        bad[0x3c327f]^=1
        with self.assertRaisesRegex(ValueError,'Native army menu'):
            u.changes(bad)
