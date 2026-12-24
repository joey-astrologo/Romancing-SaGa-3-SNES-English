"""Independent coverage for the three-record Blind overlay and paired captures."""
import struct
import unittest

from tools import battle, popup_status as status, popup_english as en, regression as r


class PopupStatus(unittest.TestCase):
    def test_overlay_scope_and_compression(self):
        rom = r.rom_bytes()
        baseline = en.build(rom)
        trial = status.build(rom)
        restored = bytearray(trial)
        restored[0xFFDC:0xFFE0] = baseline[0xFFDC:0xFFE0]
        digest = sum(trial)&65535
        self.assertEqual(struct.unpack_from("<HH",trial,0xFFDC),(digest^65535,digest))
        for pos,size,_ in status.RECORDS:
            self.assertNotEqual(trial[pos:pos+size],baseline[pos:pos+size])
            restored[pos:pos+size] = baseline[pos:pos+size]
        self.assertEqual(restored,baseline)
        decoded = [tile for tile,_ in en.candidate_tiles(trial)]
        self.assertEqual(decoded,[status.changed_tiles()[i] for i in (0x6D,0x6F,0x8F)])
        with self.assertRaises(ValueError):
            status.build(trial)

    def test_one_frame_delay_of_last_glyph(self):
        raw = bytes(9248)
        trial = bytearray(raw)
        tiles = status.changed_tiles()
        for i,tile in tiles.items():
            start = 1056+32*i
            trial[start:start+32] = tile
        status.compare(12957,raw,trial,tiles)
        for tick in (12955,12956,12991):
            with self.assertRaises(ValueError):
                status.compare(tick,raw,trial,tiles)
        trial[1056+32*0x8F:1056+32*0x90] = bytes(32)
        status.compare(12956,raw,trial,tiles)
        for i in (68,962,1056,1056+32*0x44,1056+32*0x6D,9247):
            changed = trial.copy()
            changed[i] ^= 1
            with self.assertRaises(ValueError):
                status.compare(12956,raw,changed,tiles)

    def test_rendered_blind(self):
        data = bytearray(9248)
        struct.pack_into("<7H",data,962,0x7FFF,0x77BD,0x6F7B,0x6739,0x5EF7,0x56B5,0)
        for col,(_,_,tile) in enumerate(status.RECORDS):
            data[68+4*col:72+4*col] = bytes((76+8*col,200,tile-1,0x3A))
            start = 1056+32*tile
            data[start:start+32] = status.changed_tiles()[tile]
        pattern = status.state("english",12984,data)
        self.assertEqual(battle.visual_key(pattern),status.SETTLED["english"][1])
        for case,tick in (("english",12990),("confuse",12984)):
            with self.assertRaises(ValueError):
                status.state(case,tick,data)
        for i in (70,71,516,962):
            changed = data.copy()
            changed[i] ^= 4
            with self.assertRaises(ValueError):
                status.state("english",12984,changed)

    def test_alternate_miss_read_count_and_position(self):
        rows = ["12718 flags B6FF 80 40","12718 call C1B8FC 40 02",
                "12718 call C1B9EE 0A 02","12718 call C1B9EE 0B 02"]
        for tick in range(12727,12758):
            rows.extend([f"{tick} layout E8CA2A 1A",f"{tick} layout E8CA2E 1B"])
        rows.append("12768 done")
        status.check_trace("alternate",rows)
        for index in (0,1,2,4,65,-1):
            changed = rows.copy()
            del changed[index]
            with self.assertRaises(ValueError):
                status.check_trace("alternate",changed)


if __name__=="__main__":
    unittest.main()
