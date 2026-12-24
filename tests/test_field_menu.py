"""High-resolution main menu, shared storage and the opening route guard."""
import json
import sqlite3
import struct
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import compatibility, field_build, field_check, field_menu as m, gear_labels
from tools import latest, menu_cells, regression as r, shop_prompts, slot_check, storage


class FieldMenu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = field_build.roster.build()
        cls.trial = field_build.build(cls.parent)
        cls.names = m.formations(cls.parent[1])

    def test_cartridge(self):
        rom,image,report,*_ = self.trial
        self.assertEqual(r.sha(image),"2c6b9b92369502b8ffd831bc6729a76d4cbac1d607b4dd4d3e086a1fbecedc25")
        patch = latest.ips(image,report["spans"])
        self.assertEqual(r.sha(patch),"61389e82adf3a85806b43bd46b307e4ac1d5b84bda34ce9f9a0aa260a4f93c09")
        self.assertEqual(latest.apply(rom,patch),image)
        self.assertEqual((len(self.trial[5]),report["passages"]),(1215,103))
        self.assertEqual(sum(size for _,size in report["script_gaps"]),4384)

    def test_reserved_keyboard_and_menu_spans(self):
        rom,base,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            available = storage.runs(rom,storage.reserved(db,rom,report),minimum=8)
        for module in field_build.MODULES:
            for pos,data in field_build.edits(base,module):
                if len(data)>=8 and pos not in (0x53B25,gear_labels.HOOK):
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in available),hex(pos))
        self.assertEqual(base[0x52D00:0x52E00],self.trial[1][0x52D00:0x52E00])

    def test_labels_and_context(self):
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            terms = dict(db.execute("SELECT id,en FROM strings WHERE category='system'"))
        self.assertEqual(m.COMMANDS,tuple(terms[i] if i else 'Events' for i in (392,394,393,391,0,395,397,396)))
        self.assertEqual(m.HEADINGS,("Formation","Location","Funds"))
        self.assertEqual([i for i,v in enumerate(self.names) if not v],[20,21,22,23,27,28])
        self.assertEqual(self.names[11:15],["Free For All"]*4)
        self.assertEqual(len(set(self.names)-{None}),17)

    def test_every_pointer_and_row(self):
        image = self.trial[1]
        rows = list(m.fields())
        self.assertEqual([(x,y) for x,y,_,_ in rows],
                         [(18,y) for y in range(3,18,2)]+[(17,y) for y in (20,22,24)])
        expected = []
        for i,(x,y,text,offset) in enumerate(rows):
            record = struct.unpack_from("<BBB4H",image,m.LAYOUT+i*11)
            self.assertEqual(record,(x,y,4,*range(0x250+16*i,0x260+16*i,4)))
            expected.append(shop_prompts.cell_data(text,4,offset))
        self.assertEqual(image[m.LAYOUT+11*11],255)
        expected.extend(shop_prompts.cell_data(name,10,1) if name else None for name in self.names)
        pos = menu_cells.TABLE
        for i,data in enumerate(expected):
            cells = 4 if i<11 else 10
            for j in range(cells):
                ptr = struct.unpack_from("<H",image,pos)[0]
                pos += 2
                if data is None:
                    self.assertEqual(ptr,0)
                else:
                    offset = 0x170000+ptr
                    self.assertTrue(m.TILES<=offset<=0x17DFE0 or menu_cells.TABLE+728<=offset<=m.LAYOUT-32)
                    self.assertEqual(image[offset:offset+32],data[j*32:j*32+32])

    def test_reject_wrong_menu_inputs(self):
        for address in (m.TILES,m.LAYOUT,m.CODE,menu_cells.TABLE,0x53B25,0x5D7E4,0x3D013F):
            base = bytearray(self.parent[1])
            base[address] ^= 1
            with self.subTest(address=address),self.assertRaises(ValueError):
                m.edits(base)

    def test_opening_guard(self):
        image = self.trial[1]
        self.assertEqual(image[0x53411:0x5341E],bytes.fromhex("A5 00 D0 03 4C E0 29 A9 26 85 06 A7 75"))
        self.assertEqual(image[0x5341E:0x53446],self.parent[1][0x5341E:0x53446])
        self.assertEqual(image[gear_labels.GUARD:gear_labels.GUARD+13],
                         bytes.fromhex("20 D4 F9 A9 26 85 06 20 AA 2A 4C 21 34"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"storage.tsv").write_text("240 exec C5F96C 000000 0000 0 0\n")
            with self.assertRaisesRegex(ValueError,"Unexpected exec"):
                compatibility.storage(folder,self.trial,[])

    def test_reject_wrong_reader(self):
        for pos in (menu_cells.CODE,0x5F97D):
            base = bytearray(self.parent[1])
            base[pos] ^= 1
            with self.assertRaises(ValueError):
                menu_cells.edits(base)

    def test_save_versions(self):
        cases = list(slot_check.matrix(("roster","field")))
        self.assertEqual(len(cases),36)
        self.assertEqual({key for _,key,_,_ in cases},{"roster","field","japanese"})
        self.assertEqual(set(json.loads((r.TEST/"field-slots.json").read_text())),set(r.LIBRETRO))
