"""Battle attack item sources, staging bounds and optional Mesen replay."""
import unittest
from unittest.mock import patch
from tools import item_attack as a


class AttackItems(unittest.TestCase):
    def test_sources(self):
        image=a.r.rom_bytes()
        rows=a.p.records(image)
        self.assertEqual([(rows[k]["name"],rows[k]["width"]) for k in a.CASES],
                         [("Faerie Stone",68),("Celestial Dust",76),("Everfrost Crystal",95)])
        self.assertEqual([len(a.p.battle_brook.tiles(name,n,False)) for name,_,_,n,_ in a.NAMES.values()],
                         [352,352,416])
        self.assertEqual(a.p.use.heading.rows.LINES[164],
                         ("Item, 1-Handed","Deals damage to an enemy in battle."))
        with self.assertRaisesRegex(ValueError,"f1e1457c"):
            a.edits(image)

    def test_assembly(self):
        data=a.p.battle_brook.name_entry.assemble("item_attack")
        self.assertLessEqual(len(data),512)
        self.assertEqual(data[0x180:0x184],bytes.fromhex("08c22048"))
        self.assertEqual(data.count(bytes.fromhex("547e5d")),2)
        self.assertEqual(data.count(bytes.fromhex("22e00eea")),2)
        self.assertEqual(data[0x100:0x104],bytes.fromhex("08c22048"))

    @unittest.skipUnless(a.p.weapon.CART.exists(),"Needs private Inventory cartridge")
    def test_guards(self):
        image=a.parent()
        edits=a.edits(image)
        self.assertEqual([pos for pos,_ in edits],
                         [0x2380f,0x23813,0x2384b,0x2cc41,0x2cc78,0x5d4000,0x5d4200,0x5d4360,0x5d44c0])
        self.assertEqual(edits[-1][0]+len(edits[-1][1]),0x5d4660)
        trial=a.apply(image)
        self.assertEqual(a.r.sha(trial),a.TRIAL)
        self.assertEqual(trial[0xffdc:0xffe0],trial[0x40ffdc:0x40ffe0])
        for pos in [0x2380f,*[p for p,_,_ in a.HOOKS],0x3d02b8,0x5d4400]:
            changed=bytearray(image)
            changed[pos]^=1
            with patch.object(a.w,"TRIAL",a.r.sha(changed)),self.assertRaises(ValueError):
                a.edits(changed)

    @unittest.skipUnless(all((a.ROOT/"trial/retained"/case/"image.sha256").exists()
                            for case in (*a.p.CASES,"quality","supreme")) and
                         (a.ROOT/"punch/supreme/trial/image.sha256").exists(),"Needs local attack captures")
    def test_replay(self):
        report=a.verify()
        self.assertEqual(len(report),8)
        self.assertEqual([report[k]["punch_frame"] for k in ("balm","panacea","supreme")],[9928,9928,10018])
        self.assertEqual([report[case]["damage"] for case in a.CASES.values()],[[264],[397,397],[284,280]])
        self.assertEqual([report[case]["ink"] for case in a.CASES.values()],[[300]*2,[349]*5,[414]*5])
        self.assertEqual(sum(v.get("vram",0) for v in report.values()),144)
