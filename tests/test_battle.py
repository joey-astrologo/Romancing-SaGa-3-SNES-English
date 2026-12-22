"""Exercise the sprite decoder and regression failures with synthetic inputs."""
import unittest

from tools import battle


class BattleTests(unittest.TestCase):
    def test_plane_order_and_horizontal_orientation(self):
        record = bytes([0,24,0x80])+bytes(7)+bytes([0x40])+bytes(7)+bytes([0x01])+bytes(7)
        tile = battle.expand(record)
        self.assertEqual(list(battle.pixels(tile)), [1,2,0,0,0,0,0,4]+[0]*56)
        with self.assertRaises(ValueError):
            battle.expand(record[:-1])
        with self.assertRaises(ValueError):
            battle.expand(bytes(26))
        with self.assertRaises(ValueError):
            list(battle.pixels(tile[:-1]+b"\x01"))

    def test_shared_tile_and_digit_boundary(self):
        self.assertEqual(battle.locations(7), (0x22F950,0x89E0))
        self.assertEqual(battle.locations(8), (0x22F98A,0x8C20))
        self.assertEqual(battle.locations(11), (0x22F9D8,0x8CE0))
        self.assertEqual(set(battle.WORDS["miss"]) & set(battle.WORDS["stun"]), {11})
        with self.assertRaises(ValueError):
            battle.locations(15)

    def test_sprite_corruption_is_detected(self):
        rom = bytearray(0x26FA00)
        video = bytearray(4096)
        for i in range(15):
            address, _ = battle.locations(i)
            rom[address+1] = 24
        battle.verify_sprites(rom, video)
        for pos in [0x10, 0x820, 0xCE0, 0xD60]:
            with self.subTest(pos=pos):
                changed = video.copy()
                changed[pos] = 255
                with self.assertRaises(ValueError):
                    battle.verify_sprites(rom, changed)

    def test_reference_includes_coordinates_and_color(self):
        original = battle.visual_key({(2,2): (255,255,255)})
        for pattern in [{(2,3): (255,255,255)}, {(2,2): (255,255,254)}]:
            self.assertNotEqual(battle.visual_key(pattern), original)
