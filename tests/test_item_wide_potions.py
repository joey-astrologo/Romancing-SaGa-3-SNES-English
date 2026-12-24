"""Guarded width changes for the two longer healing potions."""
import unittest
from unittest.mock import patch
from tools import item_wide_potions as w


class WidePotionTests(unittest.TestCase):
    def test_records_and_calls(self):
        rom=w.r.rom_bytes()
        rows=w.p.records(rom)
        self.assertEqual([(rows[i]['name'],rows[i]['width']) for i in (1,2)],
                         [('Quality Balm',67),('Supreme Balm',74)])
        code=w.p.battle_brook.name_entry.assemble('item_wide_potions')
        for pos,idx,target in w.HOOKS:
            self.assertEqual(code[idx:idx+4],b'\x22'+target.to_bytes(3,'little'))
        for label in w.NAMES.values():
            with self.assertRaisesRegex(ValueError,'Clipped'):
                w.p.battle_brook.tiles(label,4,False)
            self.assertEqual(len(w.p.battle_brook.tiles(label,5,False)),352)
        with self.assertRaisesRegex(ValueError,'141d5635'):
            w.edits(rom)

    @unittest.skipUnless(w.p.weapon.CART.exists(),'Needs private Inventory cartridge')
    def test_changes_and_guards(self):
        parent=w.parent()
        edits=w.edits(parent)
        self.assertEqual([p for p,_ in edits],sorted([p for p,_,_ in w.HOOKS]+[w.CODE,w.CODE+256,w.CODE+608]))
        self.assertEqual(edits[-1][0]+len(edits[-1][1]),0x5d0bc0)
        trial=w.apply(parent)
        self.assertEqual(w.r.sha(trial),w.TRIAL)
        self.assertEqual(trial[0xffdc:0xffe0],trial[0x40ffdc:0x40ffe0])
        for pos in [p for p,_,_ in w.HOOKS]+[w.CODE,0x3d0288,0x3d0290]:
            changed=bytearray(parent)
            changed[pos]^=1
            with patch.object(w.p,'TRIAL',w.r.sha(changed)),self.assertRaises(ValueError):
                w.edits(changed)

    @unittest.skipUnless((w.ROOT/'retained/depetrifier/image.sha256').exists(),'Needs seven local recordings')
    def test_samples(self):
        report=w.verify()
        self.assertEqual(len(report),5)
        self.assertEqual(report['quality']['ink'],[359]*3)
        self.assertEqual(report['supreme']['ink'],[364]*5)
        self.assertEqual(sum(r.get('vram',0) for r in report.values()),96)
        for sample in report.values():
            self.assertEqual(sample['snapshots'],68)
