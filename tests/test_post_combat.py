"""Offline guards for assisted combat and the two native result branches."""
import unittest

from tools import post_combat as combat, regression as r
from tools import windows


class Battles(unittest.TestCase):
    def test_original_battles_and_loss_controls(self):
        rom = r.rom_bytes()
        for key,(_,enemy,_,offset,*_) in combat.ENCOUNTERS.items():
            self.assertEqual(rom[offset:offset+2],bytes([0x19,enemy]))
            gate = offset+0x16 if key=="A16" else 0x3CC892
            self.assertEqual(rom[gate:gate+9],bytes.fromhex("337212 4f0b 4f4f 0b47"))
            self.assertEqual(windows.decode(rom,offset,offset+2)[offset].args,(enemy,))

    def test_reject_flag_write_or_in_battle_edit(self):
        base = [line.split() for line in ("7861 setup 008D E6","7861 setup 008E 06","8098 battle FBE005 1A 025F")]
        combat.verify_setup(base,"6E6",False)
        for extra in ("9000 flag 72 10 00","8200 setup 2014 01","9010 setup F4A3 00"):
            with self.subTest(extra=extra),self.assertRaises(ValueError):
                combat.verify_setup(base+[extra.split()],"6E6",False)

    def test_reject_partial_enemy_hp_and_missing_action(self):
        rows = [line.split() for line in ("1 hp 16000 999 99","2 action 153D 1B 80",
                "3 hp 13619 999 93","4 hp 6579 853 87","5 hp 822 575 81","6 hp 0 674 75")]
        self.assertEqual(combat.health(rows,"6E6",True),[16000,13619,6579,822,0])
        for bad in (rows[1:],rows[:1]+rows[2:],rows[:-1],rows[:-1]+["6 hp 0 0 75".split()]):
            with self.assertRaises(ValueError):
                combat.health(bad,"6E6",True)

    def test_reject_surviving_player_in_defeat_control(self):
        rows = [line.split() for line in ("1 hp 16999 145 26","2 action 153D 05 80",
                "3 hp 16992 145 26","4 hp 16992 0 26")]
        self.assertEqual(combat.health(rows,"A16",False),[16999,16992])
        with self.assertRaises(ValueError):
            combat.health(rows[:-1],"A16",False)
