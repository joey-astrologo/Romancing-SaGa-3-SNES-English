"""Ash-only spell gate, paired control and mixed-evidence rejection."""
import unittest

from tools import ash_spells as s


def branch(rom,pc):
    return pc+2+int.from_bytes(rom[pc+1:pc+2],"little",signed=True)


@unittest.skipUnless(s.BASE.is_file() and s.spells.CART.is_file(),"requires private Ash and Radom images")
class AshSpells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.BASE.read_bytes()
        cls.image=s.overlay(cls.base)

    def test_command_dispatch(self):
        image=self.image
        # Equality branch becomes unsigned >=. The old lower-pointer
        # fallthrough and the original incoming status flags are preserved.
        self.assertEqual(image[0x3fe634:0x3fe63c],bytes.fromhex("c220a5aac95628b0"))
        self.assertEqual(branch(image,0x3fe63b),s.PARRY)
        self.assertEqual(image[s.PARRY],0xd0)
        spell=branch(image,s.PARRY)
        self.assertEqual(image[spell:spell+4],bytes.fromhex("5c80535b"))
        self.assertEqual(image[s.PARRY+2:s.PARRY+8],bytes.fromhex("a57ec90406d0"))
        self.assertEqual(branch(image,s.PARRY+7),s.ORIGINAL)
        self.assertEqual(image[s.PARRY+9:spell],self.base[s.PARRY+7:s.PARRY+35])
        self.assertEqual(image[0x5b5032:0x5b5036],bytes.fromhex("5c3de6ff"))

    def test_rollback_and_mp(self):
        self.assertEqual(s.r.sha(self.base),s.CONTROL)
        self.assertEqual(s.r.sha(self.image),s.TRIAL)
        p=s.spells.mp.POS
        self.assertEqual(self.image[p:p+16],s.spells.mp.MP)
        restored=bytearray(self.image)
        end=0
        for pc,chunk in s.edits(s.spells.CART.read_bytes()):
            self.assertGreaterEqual(pc,max(end,0x50000))
            end=pc+len(chunk)
            self.assertEqual(self.image[pc:end],chunk)
            restored[pc:end]=self.base[pc:end]
        self.assertLessEqual(end,0x5b5800)
        self.assertEqual(s.spells.parent.pine.join.banner.checksum(restored),self.base)

    def test_collision(self):
        for p in (s.PARRY,s.PARRY+40,s.ORIGINAL,0x5b5032,s.spells.mp.POS):
            with self.subTest(pc=hex(p)):
                image=bytearray(self.base)
                image[p]^=1
                with self.assertRaises(ValueError):
                    s.overlay(bytes(image))

    def test_require_explicit_join(self):
        previous=s.spells.overlay(self.base)
        for verify in (s.spells.verify,s.spells.verify_bosses):
            with self.assertRaisesRegex(ValueError,"spell trial|boss image"):
                verify(None,self.base,self.image)
            with self.assertRaisesRegex(ValueError,"spell trial|boss image"):
                verify(None,self.base,previous,ash=True)
            with self.assertRaisesRegex(ValueError,"Ash spell control"):
                verify(None,s.spells.CART.read_bytes(),self.image,ash=True)

    @unittest.skipUnless((s.ROOT/"forest/7/image.sha256").is_file(),"requires private paired recordings")
    def test_recordings(self):
        report=s.verify()
        self.assertEqual(report["army_frames"],18347)
        self.assertEqual(report["bosses"],{"A16":3,"6E6":4})
        self.assertEqual(report["panels"],dict(sha256=s.TRIAL,spells=2,battle_frames=5600,gap=3,cost=1))
        forest=report["forest"]
        self.assertEqual(sum(x["frames"] for x in forest),54517)
        self.assertEqual([x["roaming"] for x in forest],[None,13801,None,14663,None,None,14719,None])
        self.assertEqual([x["trial"]["load"] for x in forest],
                         [None,15849,15571,None,15375,14186,15480,14902])
        self.assertTrue(all(x["return_delta"]==0 for x in forest))


if __name__=="__main__":
    unittest.main()
