"""Regression checks for the corrected private standard cartridge."""
import unittest
from tools import juniper_journal as t


class JuniperJournal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=(t.latest.DEST/t.j.ROM).read_bytes()
        cls.image=t.source()
        cls.original=t.r.rom_bytes()

    def test_native_rows(self):
        v=t.check_journal()
        self.assertEqual(v,[dict(rows=1,states=1331),dict(rows=18,states=2011)])
        stats=t.events.verify(t.events.ROOT/'juniper-full',self.parent,self.image)
        self.assertEqual((stats['records'],stats['selector'],stats['shots']),(456,123,27))

    def test_mask_relocations(self):
        e=t.events
        v=e.verify_dictionary(self.parent,self.image)
        self.assertEqual(v['columns'],1304)
        changed=bytearray(self.image)
        changed[e.DEST[e.COLUMN]+8]^=32
        with self.assertRaisesRegex(ValueError,'Changed skill'):
            e.verify_dictionary(self.parent,bytes(changed))
        changed=bytearray(self.image)
        changed[e.COLUMN:e.END]=self.parent[e.COLUMN:e.END]
        with self.assertRaisesRegex(ValueError,'Selector'):
            e.verify_dictionary(self.parent,bytes(changed))
        with self.assertRaises(ValueError):
            e.apply(self.image)

    def test_fields(self):
        self.assertEqual(t.check_play(t.ROOT),{k:dict(frames=25300,screens=6) for k in ('julian','khalid')})

    def test_lists(self):
        pages=t.check_lists(t.ROOT,self.parent,self.image)
        self.assertEqual(set(pages),{entry[0] for entry in t.j.brook_preview.LISTS})

    def test_ips(self):
        rowan,_,parent=t.j.builds()
        trial=t.repaired(parent)
        patch=t.latest.ips(trial[1],trial[2]['spans'])
        self.assertEqual(t.r.sha(patch),t.PATCH)
        self.assertEqual(t.latest.apply(self.original,patch),self.image)
        saves=t.j.slot_check.verify(t.ROOT,rowan,trial,t.j.command_preview.builds()[1][1],t.j.VERSIONS)
        self.assertEqual((saves['writes'],saves['reloads']),(9,27))
