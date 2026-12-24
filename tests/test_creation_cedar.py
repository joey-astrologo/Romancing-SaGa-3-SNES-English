"""Display-only keyboard defaults, exact source guards and M/W separation."""
import struct
import unittest

from tools import creation_cedar as cedar, creation_grove, creation_vale, latin, name_entry
from tools import party_names, player_names, regression as r, status_panel


class CreationCedar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        native=r.rom_bytes()
        base=bytearray(native)
        for pos,data in (*player_names.keyboard_edits(native),*status_panel.pack(status_panel.titles(native))):
            base[pos:pos+len(data)]=data
        cls.parent=creation_grove.apply(creation_vale.apply(bytes(base)))
        cls.trial=cedar.apply(cls.parent)

    def test_map_only_changes_on_default_path(self):
        spans=dict(cedar.edits(self.parent))
        self.assertEqual(list(spans),[0x58B87,0x58ED3,0x69A00,0x26ED08])
        self.assertEqual(self.parent[0x58B86:0x58B8B],bytes.fromhex("a0 de 03 84 44"))
        self.assertEqual(self.trial[0x58B86:0x58B8B],bytes.fromhex("a0 ce 03 84 44"))
        self.assertEqual(self.parent[0x58B88:0x58ED3],self.trial[0x58B88:0x58ED3])
        self.assertEqual(self.parent[0x58ED8:0x69A00],self.trial[0x58ED8:0x69A00])
        self.assertEqual(self.parent[0x26EE00:],self.trial[0x26EE00:])
        self.assertEqual(len(spans[cedar.CODE]),77)
        self.assertEqual(spans[cedar.ERASE],bytes.fromhex("22 08 ed e6 ea"))
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)

    def test_all_default_names_fit_the_original_slot_counts(self):
        for actor,name in enumerate(party_names.NAMES):
            stock=self.trial[0x3D1480+actor*8:0x3D1488+actor*8]
            count=len(stock.rstrip(b"\x50"))
            self.assertEqual(count,(4,3,2,4,4,4,3,4)[actor])
            self.assertLessEqual(latin.compose(name,cedar.batch.FONT)[1]-2,count*16)
            row=creation_vale.DATA+128*actor
            mask=status_panel.tiles(name,count)[::2]
            self.assertEqual(self.trial[row:row+128],mask.ljust(128,b"\0"))
            self.assertLessEqual(0x3CE+count*4,0x3DE)

    def test_outer_columns_only_on_two_high_resolution_glyphs(self):
        pointer,original=name_entry.table(2)
        changed=self.trial[cedar.ATLAS:cedar.ATLAS+2048]
        self.assertEqual(cedar.REPLACEMENTS,{cedar.ATLAS:r.sha(original)})
        self.assertEqual(self.trial[0x69100:0x69A00],self.parent[0x69100:0x69A00])
        self.assertEqual(self.trial[0x6A200:cedar.CODE],self.parent[0x6A200:cedar.CODE])
        for letter,code in name_entry.CODES.items():
            start=struct.unpack_from("<H",pointer,2*code)[0]-0x9A00
            def pixels(data):
                return {(x,y)for x in range(16)for y in range(16)
                        if data[start+128*(y//8)+8*(x//8)+y%8]&(128>>(x%8))}
            old,new=pixels(original),pixels(changed)
            with self.subTest(letter=letter):
                self.assertEqual(old!=new,letter in "MW")
                self.assertEqual(new,{(x,y)for x,y in old if 0<x<15})

    def test_reject_drift_and_overlaps(self):
        for address in (cedar.SLOT,cedar.ERASE,cedar.CODE,cedar.ATLAS+2047,creation_grove.CODE,
                        0x58AC7,0x58E2E,0x52980,0x52B00,0x3D1480,0x3FFFFF):
            damaged=bytearray(self.parent)
            damaged[address]^=1
            with self.subTest(address=address),self.assertRaises(ValueError):
                cedar.edits(damaged)
