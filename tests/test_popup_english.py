"""Guard the temporary English artwork, original layout IDs and trace coverage."""
import struct
import unittest

from tools import battle, popup_english as en, popup_oam as oam, regression as r


class EnglishFeedback(unittest.TestCase):
    def test_cartridge_scope(self):
        original = r.rom_bytes()
        trial = en.build(original)
        self.assertEqual(len(original),len(trial))
        self.assertEqual(original[:0xFFDC],trial[:0xFFDC])
        self.assertEqual(original[0xFFE0:en.START],trial[0xFFE0:en.START])
        self.assertEqual(original[en.END:],trial[en.END:])
        digest = sum(trial)&0xFFFF
        self.assertEqual(struct.unpack_from("<HH",trial,0xFFDC),(digest^0xFFFF,digest))
        with self.assertRaises(ValueError):
            en.build(trial)

    def test_tile_boundaries(self):
        # Parse independently. Each 24-byte tile must end on a run boundary.
        source = iter(en.build(r.rom_bytes())[en.START:en.END])
        for index in range(0x64,0x6C):
            data = bytearray()
            while len(data)<24:
                value = next(source)
                data.extend([value] if value else bytes(next(source)))
            self.assertEqual(data,en.replacements().get(index,bytes(24)))
        self.assertIsNone(next(source,None))
        self.assertEqual(en.compress(bytes(24)),bytes((0,24)))
        with self.assertRaises(ValueError):
            en.compress(bytes(25))

    def test_neighboring_records_preserved(self):
        source = r.rom_bytes()
        candidates = list(en.candidate_tiles(source))
        self.assertEqual(list(en.candidate_tiles(en.build(source))),candidates)
        self.assertEqual([offset for _,offset in candidates],[0xDA0,0xDE0,-1])
        self.assertEqual([sum(0<v<7 for v in battle.pixels(tile)) for tile,_ in candidates],
                         [15,5,12])

    def test_pinned_artwork_and_right_edge(self):
        for name,reference in {
            "miss":"b07c60218d3a4f40b71b9b5023997ce67ec3b53f66c7ce382e353b2e9eadfdac",
            "stun":"c2aa854127bb344804adcf4d76d73732a86d35880119aade98878fea53018ade",
        }.items():
            self.assertEqual(battle.visual_key(en.compose(oam.expected(name,30))),reference)
            for t in range(31):
                ink = en.compose(oam.expected(name,t))
                self.assertTrue(all(0<=x<256 and 0<=y<224 for x,y in ink))

    def test_shadow_stops_before_shared_s(self):
        self.assertTrue(all((b&0x80)==0 for b in en.replacements()[0x67]))
        ink = en.compose(oam.expected("miss",30))
        self.assertEqual(sum(color!=(0,0,0) for color in ink.values()),47)

    def test_shared_assignment_and_corruption(self):
        rows = [*en.assignments(),"12800 C1C295 7ECC4A 0C 0006 0048"]
        self.assertEqual(len(rows),621)
        self.assertIn("11050 C1C295 7ECC46 66 001B 0044",rows)
        self.assertIn("12728 C1C295 7ECC4A 66 001B 0048",rows)
        en.verify_assignments(rows)
        for changed in (rows[:-1],rows[4:],rows[:1]+rows[2:3]+rows[1:2]+rows[3:]):
            with self.assertRaises(ValueError):
                en.verify_assignments(changed)

    def test_video_allowlist_and_lifetime(self):
        original = bytes(5152)
        trial = bytearray(original)
        for index,raw in en.replacements().items():
            start = 1056+index*32
            trial[start:start+32] = battle.expand(bytes((0,24))+raw)
        for frame in (11048,11082,12726,12760):
            en.compare(trial,original,frame)
        for frame in (11047,11083,12725,12761):
            with self.assertRaises(ValueError):
                en.compare(trial,original,frame)
        for offset in (68,962,1056,1056+0x61*32,1056+0x64*32,1056+0x6D*32,5151):
            broken = trial.copy()
            broken[offset] ^= 1
            with self.assertRaises(ValueError):
                en.compare(broken,original,11072)


if __name__=="__main__":
    unittest.main()
