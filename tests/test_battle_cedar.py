"""Guard both boss command fields and the original speech path."""
from contextlib import closing
import sqlite3
import unittest

from tools import batch, battle_cedar as b, grove_build, latin, regression as r


class CedarCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = grove_build.build()[1]
        cls.image = b.apply(cls.base)

    def test_steam_records(self):
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            item, = db.execute("""SELECT offset,raw,archive_en,unity_en,status FROM slots
                                   WHERE category='items' AND slot=17""")
            skill, = db.execute("""SELECT name,archive_ja,archive_en FROM skill_review
                                    WHERE skill=27""")
        self.assertEqual(item,(0x3D0308,self.base[0x3D0308:0x3D0310],b.BLADE,b.BLADE,"consistent"))
        self.assertEqual(skill,("分身剣","分身剣",b.SKILL))

    def test_preserve_hooks_and_speech(self):
        self.assertEqual(r.sha(self.image),"f9740f10f97d04e0ed8b1a15d782069722720742d762551de7f7fc8819869554")
        spans = b.edits(self.base)
        self.assertTrue(all(p+len(data)<=q for (p,data),(q,_) in zip(spans,spans[1:])))
        self.assertEqual(self.image[0x23813:0x23817],self.base[0x23813:0x23817])
        self.assertEqual(self.image[0x2CB00:0x2CD00],self.base[0x2CB00:0x2CD00])
        self.assertIn(bytes.fromhex("5c 40 e1 ff"),self.image[0x2A0EE0:0x2A0F80])
        self.assertIn(bytes.fromhex("5c 00 e1 ff"),self.image[0x19FAA2:0x19FB40])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_tiles(self):
        for p,text,width in ((0x19FB40,b.BLADE,103),(0x19FD00,b.SKILL,74)):
            ink,span = latin.compose(text,batch.FONT)
            self.assertEqual(span,width)
            edge = {(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}
            self.assertTrue(all(0<=x<104 and 0<=y<16 for x,y in edge))
            for half in range(2):
                pos = p+half*224
                self.assertEqual(self.image[pos:pos+16],bytes.fromhex("fc85fc86")*4)
            for y in range(16):
                for x in range(104):
                    pos = p+224*(y//8)+16+16*(x//8)+2*(y%8)
                    value = sum(((self.image[pos+i]>>(7-x%8))&1)<<i for i in (0,1))
                    expected = 1 if (x,y) in ink else 3 if (x,y) in edge else 2*((x+y)&1)
                    self.assertEqual(value,expected)
        with self.assertRaises(ValueError):
            b.panel("Dragon Scale Shield")

    def test_changed_sources_and_reserved_bytes(self):
        for pos in (0x3D0308,0x3D28CE,*(p for p,_ in b.edits(self.base))):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                image = bytearray(self.base)
                image[pos] ^= 1
                b.edits(image)
