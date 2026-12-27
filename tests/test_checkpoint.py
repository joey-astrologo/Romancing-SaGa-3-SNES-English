from contextlib import closing
import sqlite3
import unittest
from tools import checkpoint as c, cartridge_audit as audit, cartridge


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.proof=c.baseline()
        cls.digest=cls.proof['sha256']

    def test_staged(self):
        self.assertEqual(self.proof['glyphs'],86)
        self.assertEqual(self.proof['ips_bytes'],4406280)
        self.assertEqual(audit.paging(self.rom),{1:61,2:84})

    def test_guard(self):
        rom,sha=self.rom,self.digest
        def edit(at):
            return at,rom[at:at+1],bytes([rom[at]^1])
        a=edit(0x738400)
        for rows in ([a,a],[(a[0],a[2],a[1])],[edit(0x40ffdc)],[edit(0xfffc)],
                     [edit(cartridge.FINAL_WIDTHS)],[edit(cartridge.TRIAL_MASKS)],
                     [(-1,b'0',b'1')],[(len(rom),b'0',b'1')]):
            with self.assertRaises(ValueError):
                c.compose(rom,sha,rows)
        altered=c.compose(rom,sha,[a])
        with self.assertRaisesRegex(ValueError,'declared writes'):
            c.verify(rom,sha,[],altered,c.r.sha(altered))

    def test_steam_rows(self):
        with closing(sqlite3.connect((c.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            def label(lines,width=96):
                return c.text_rows(db,'system',961,lines,width,1)
            pixels=label(['Buy Business'])[0]['pixels']
            self.assertEqual(label(['Buy Business'],pixels)[0]['pixels'],pixels)
            for text in ['Buy Services','BuyBusiness','']:
                with self.assertRaises(ValueError):
                    label([text])
            with self.assertRaisesRegex(ValueError,'pixel'):
                label(['Buy Business'],pixels-1)
            with self.assertRaisesRegex(ValueError,'panel'):
                label(['Buy','Business'])
            self.assertEqual(c.field_pages(db,48539,9,3)[0][0]['text'],'Where...am I...?')
            for key in (48441,48452,48542):
                with self.assertRaises(ValueError):
                    c.field_pages(db,key,14,4)

    def test_ownership(self):
        data=audit.survey(self.rom)
        self.assertEqual({k:v['marks'] for k,v in data.items()},
                         {'4D':4846,'4F':2027,'73':3467,'75':7069})
        self.assertEqual(sum(v['scripts'] for v in data.values()),309)
        for group in data.values():
            held=[*group['occupied'].values(),*audit.RESERVED.values()]
            for lo,hi in group['ranges']:
                self.assertEqual((lo%8,hi%8),(0,0))
                self.assertTrue(all(hi<=x or lo>=y for x,y in held))
                self.assertEqual(self.rom[lo:hi],c.r.rom_bytes()[lo-0x400000:hi-0x400000])
