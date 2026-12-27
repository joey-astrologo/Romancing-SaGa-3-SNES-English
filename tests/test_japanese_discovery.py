"""Regression guards for the private Japanese source search."""
import json
import unittest
from tools import discovery_art as art, discovery_report, japanese_discovery as audit


class Discovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart = audit.r.rom_bytes()
        cls.patched = audit.story_images.BLACKBERRY.read()

    def test_new_word_at_last_possible_position(self):
        glyphs,_ = audit.source()
        forms = audit.vocabulary(glyphs,['シナリオ'])
        word = self.cart[0x3ab20e:0x3ab212]
        for raw,method in [(word,'native'),('シナリオ'.encode('shift_jis'),'SJIS')]:
            data = b'\0'*17+raw
            self.assertEqual(audit.merge(audit.find(data,forms)),[[17,len(data),{method}]])
            self.assertEqual(audit.locate(data,data,glyphs,forms,[])[0]['zone'],'Outside')

    def test_unlisted_runs_and_overlap(self):
        glyphs = {b'\x20\x51':'武',b'\x20\x52':'器',b'\x20\x53':'屋'}
        data = b'\x20Q\x20R\x20S\x00QRSTUVWX'
        self.assertEqual(list(audit.independent(data,glyphs)),[(7,15,{'kana'}),(0,6,{'kanji'})])
        self.assertEqual(audit.merge([(1,5,{'a'}),(3,7,{'b'}),(7,10,{'c'})]),
                         [[1,7,{'a','b'}],[7,10,{'c'}]])

    def test_odd_and_even_offsets(self):
        tables = dict(audit.tables(self.cart))
        self.assertEqual(len(tables),182)
        dirs = list(audit.directories(self.cart,tables))
        self.assertEqual(len(dirs),9)
        self.assertEqual((dirs[-2][0],dirs[-2][1]),(0x3df8e3,0x3df943))
        tables[0x3df8e3][1] += 1
        with self.assertRaises(ValueError):
            list(audit.directories(self.cart,tables))

    def test_layout_records_and_truncation(self):
        records = list(art.layouts(self.cart))
        self.assertEqual(len(records),64)
        self.assertEqual(sum(len(rec) for _,rec in records),5841)
        self.assertEqual(sum(len(cells) for _,rec in records for _,cells,_ in rec),74540)
        with self.assertRaises(ValueError):
            list(art.packed(self.cart,records[0][0],records[1][0]-1))

    def test_bad_zero_runs(self):
        self.assertEqual(art.zero_runs(b'\1\0\3',0,3,4),(bytes([1,0,0,0]),3))
        for data in (b'\0',b'\0\0',b'\0\5',b'\0\3'):
            with self.assertRaises(ValueError):
                art.zero_runs(data,0,len(data),4)

    def test_disposable_branch(self):
        for cart in (self.cart,self.patched):
            self.assertIs(audit.army_trial(cart,False),cart)
            trial = audit.army_trial(cart,True)
            self.assertEqual(trial[:0x333fa],cart[:0x333fa])
            self.assertEqual(trial[0x333fb:],cart[0x333fb:])
            self.assertEqual(0x333fb+trial[0x333fa],0x33401)
            with self.assertRaises(ValueError):
                audit.army_trial(trial,True)

    def test_evidence_and_report(self):
        d = json.loads((audit.ROOT/'audit.json').read_text())
        self.assertEqual(d['blackberry'],audit.r.sha(self.patched))
        self.assertEqual(d['original'],audit.r.sha(self.cart))
        actual = audit.proof(audit.ROOT,self.cart,self.patched)
        self.assertEqual(json.loads(json.dumps(actual)),d['mesen'])
        self.assertEqual(discovery_report.render(d,audit.ROOT),(audit.ROOT/'index.html').read_text())
        d['mesen']['tournament']['ranks'].append(0xfefa00)
        with self.assertRaises(ValueError):
            discovery_report.render(d,audit.ROOT)
