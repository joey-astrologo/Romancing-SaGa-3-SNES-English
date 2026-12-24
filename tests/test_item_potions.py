"""Private potion command and action panel checks."""
import unittest
from unittest.mock import patch

from tools import item_potions as p


class PotionTests(unittest.TestCase):
    def test_exact_steam_records_and_fit(self):
        image=bytearray(p.r.rom_bytes())
        rows=p.records(image)
        self.assertEqual([r["width"] for r in rows.values()],[26,67,74,45,59,68,76,95])
        for i,(name,size) in p.NAMES.items():
            self.assertEqual(rows[i]["name"],name)
            self.assertEqual(rows[i]["record"],i+1)
            self.assertEqual(len(p.battle_brook.tiles(name,size,False)),32+size*64)
        image[0x3d0298]^=1
        with self.assertRaisesRegex(ValueError,"name"):
            p.records(image)

    def test_assembly_and_overlays(self):
        blob=p.battle_brook.name_entry.assemble("item_potions")
        self.assertLessEqual(len(blob),512)
        self.assertEqual(blob.count(bytes.fromhex("54 7e 5d")),2)
        for start,(_,old,new) in zip((0,32),p.HOOKS):
            self.assertEqual(blob[start:start+4],bytes.fromhex(old))
            self.assertEqual(int.from_bytes(bytes.fromhex(new)[1:],"little"),p.CODE+start)
        with self.assertRaisesRegex(ValueError,"61525b1d"):
            p.edits(p.r.rom_bytes())

    @unittest.skipUnless(p.weapon.CART.exists(),"Needs private Inventory trial")
    def test_private_cartridge(self):
        image=p.weapon.apply(p.weapon.CART.read_bytes())
        edits=p.edits(image)
        self.assertEqual([pos for pos,_ in edits],
                         [0x23813,0x2cc78,p.CODE,p.CODE+512,p.CODE+672,p.CODE+896])
        self.assertEqual(edits[-1][0]+len(edits[-1][1]),p.CODE+0x4a0)
        cart=p.apply(image)
        self.assertEqual(p.r.sha(cart),p.TRIAL)
        self.assertEqual(cart[0xffdc:0xffe0],cart[0x40ffdc:0x40ffe0])
        for pos in (0x23813,0x2cc78,p.CODE+513):
            changed=bytearray(image)
            changed[pos]^=1
            with patch.object(p,"PARENT",p.r.sha(changed)),self.assertRaises(ValueError):
                p.edits(changed)

    @unittest.skipUnless((p.ROOT/"trial/depetrifier/image.sha256").exists(),"Needs local Mesen captures")
    def test_paired_recordings(self):
        report=p.verify()
        self.assertEqual([v["calls"] for v in report.values()],[5,5,3])
        self.assertEqual([v["ink"] for v in report.values()],[142,210,289])
        self.assertEqual(report["balm"]["vram"],38)
        a,b=[p.use.shot(p.ROOT/side/"balm",240) for side in ("control","trial")]
        b.putpixel((0,0),(0,0,1))
        with self.assertRaisesRegex(ValueError,"outside"):
            p.screen(a,b,"Balm",2,False)
