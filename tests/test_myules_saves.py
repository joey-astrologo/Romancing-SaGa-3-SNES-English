"""A game save, a fresh emulator and the corresponding live party."""
from unittest import TestCase
from tools import myules_persistence as p, redwood


class MyulesSaves(TestCase):
    def test_all_readers(self):
        v=p.verify()
        self.assertEqual((v['writers'],v['reloads'],v['english']),(18,96,36))
        self.assertEqual(set(v['natural']),{'bsnes','bsnes2014_accuracy'})
        self.assertEqual(v['sha256']['third'],p.s.cart.SHA)

    def test_wrong_alias_check_bytes_and_other_slots(self):
        seed=(p.ROOT/'first/battery.bin').read_bytes()
        p.validate_roll(4,seed,seed)
        for pos in (2,3,45,46,80,2711,7000):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                data=bytearray(seed)
                data[pos]^=1
                p.validate_roll(4,data,seed)
        with self.assertRaisesRegex(ValueError,'saved actor'):
            p.validate_roll(3,seed,seed)

    def test_long_run_keeps_game_data(self):
        cold=(p.ROOT/'first/battery.bin').read_bytes()
        sample=(p.ROOT/'extended/third/bsnes/battery.bin').read_bytes()
        p.extended_slot(sample,cold)
        for pos in (8,46,0x7ac,0x7c7,0x800,0x1fff):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                data=bytearray(sample)
                data[pos]^=8
                p.extended_slot(data,cold)

    def test_bad_name_correct_background(self):
        folder=p.ROOT/'aliases/snes9x/1'
        im=p.picture(folder,'status')
        p.validate_name(im,'status',1,'snes9x')
        with self.assertRaisesRegex(ValueError,'Incorrect alias'):
            p.validate_name(im,'status',0,'snes9x')
        with self.assertRaisesRegex(ValueError,'Incorrect alias'):
            p.validate_name(im,'party',1,'snes9x')

    def test_wrong_game_or_wrong_battery(self):
        seed=(p.ROOT/'roll0/battery.bin').read_bytes()
        path=p.ROOT/'reboot/bsnes/0'
        with self.assertRaisesRegex(ValueError,'Wrong cartridge'):
            p.inspect(path,p.names.SHA,'bsnes',0,seed)
        with self.assertRaisesRegex(ValueError,'changed battery'):
            p.inspect(path,p.s.cart.SHA,'bsnes',0,(p.ROOT/'roll7/battery.bin').read_bytes())

    def test_redwood(self):
        results=redwood.batteries()
        self.assertEqual([results[k]for k in ('writes','imports','restarts')],[3,24,3])
        self.assertEqual(results['cores']['snes9x']['name'],'Souffle')
        self.assertEqual(set(results['cores']),set(p.CORES))
