"""Water of Life and Squall on the private expanded Radom image."""
import unittest

from tools import combat_next as c


class CombatNext(unittest.TestCase):
    def test_scope(self):
        with self.assertRaisesRegex(ValueError,"Pine"):
            c.edits(b"")
        # The early filter keeps the prior Doppelslasher and blade dispatch.
        self.assertEqual([v&0xd0b7 for v in (0x308,0x2f40)],[0,0])
        self.assertEqual([v&0xd031 for v in (0x28ce,0x2f40)],[0,0])
        self.assertNotEqual(0x2f36&0xd031,0)

    @unittest.skipUnless(c.CART.is_file(),"requires Pine + Radom")
    def test_reversible(self):
        base=c.CART.read_bytes()
        image=c.apply(base)
        self.assertEqual(image,c.overlay(base))
        self.assertEqual(c.r.sha(image),c.SHA)
        self.assertEqual(image[0x2cbc7:0x2cc7c],base[0x2cbc7:0x2cc7c])
        self.assertEqual(image[0x3ef9c0:0x3ef9d0],c.mp.MP)
        restored=bytearray(image)
        last=0
        for start,chunk in c.edits(base):
            self.assertGreaterEqual(start,last)
            last=start+len(chunk)
            restored[start:last]=base[start:last]
        self.assertLessEqual(last,0x5b5800)
        self.assertEqual(c.parent.pine.join.banner.checksum(restored),base)

    @unittest.skipUnless(c.CART.is_file(),"requires Pine + Radom")
    def test_conflict(self):
        base=bytearray(c.CART.read_bytes())
        base[0x5b5720]^=1
        with self.assertRaisesRegex(ValueError,"conflict"):
            c.overlay(base)

    @unittest.skipUnless((c.ROOT/"trial/water/sha256.txt").is_file(),"requires battle evidence")
    def test_mesen(self):
        base=c.CART.read_bytes()
        report=c.verify(c.ROOT,base,c.apply(base))
        self.assertEqual((report["battle_frames"],report["gap"]),(5600,3))

    @unittest.skipUnless((c.ROOT/"trial/water/command.png").is_file(),"requires panel image")
    def test_stray_kanji_rejected(self):
        before,after=[c.art.picture(c.ROOT/s/"water/command.png") for s in ("control","trial")]
        after.putpixel((31,38),(222,)*3)
        with self.assertRaisesRegex(ValueError,"rail"):
            c.command(before,after,"Water of Life")

    @unittest.skipUnless((c.ROOT/"forest/7/image.sha256").is_file(),"requires extended forest recordings")
    def test_extended(self):
        reports=c.verify_follow(c.ROOT,c.apply(c.CART.read_bytes()))
        self.assertEqual([x["first"] for x in reports],[14324,None,14900,14663,None,12604,13509,None])
        self.assertEqual([x["roaming"] for x in reports],[14491,None,14900,14663,None,12604,13677,None])
        self.assertEqual([x["next_after"] for x in reports],[None,15823,15155,14982,15375,14940,15358,15318])

    @unittest.skipUnless((c.ROOT/"bosses/trial/menus6E6/sha256.txt").is_file(),"requires assisted bosses")
    def test_preserves_boss_draws(self):
        base=c.CART.read_bytes()
        self.assertEqual(c.verify_bosses(c.ROOT,base,c.apply(base)),{"A16":3,"6E6":4})

    @unittest.skipUnless((c.ROOT/"forest/0/image.sha256").is_file(),"requires item recordings")
    def test_changed_reserve_stack_rejected(self):
        f=c.parent.pine.forest
        a,b=[c.zlib.decompress((d/"forest/0/party.z").read_bytes()) for d in (c.parent.ROOT,c.ROOT)]
        changed=bytearray(b)
        changed[(14324-f.FIRST)*f.STRIDE+0x32b]^=1
        with self.assertRaisesRegex(ValueError,"inventory"):
            c.compare_item(a,changed,0)


if __name__=="__main__":
    unittest.main()
