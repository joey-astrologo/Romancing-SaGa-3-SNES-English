"""The private Yew spell follow-up keeps the battle path tied to the stock actor."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import yew_magic as m

PAIR=m.ROOT/"pair"


def relative(image,pos):
    return pos+2+int.from_bytes(image[pos+1:pos+2],"little",signed=True)


class Magic(unittest.TestCase):
    def test_parent_required(self):
        with self.assertRaisesRegex(ValueError,"Yew"):
            m.edits(b"")

    @unittest.skipUnless(m.CART.is_file(),"requires Yew")
    def test_readers_and_rollback(self):
        base=m.CART.read_bytes()
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual([(pc,len(chunk))for pc,chunk in m.edits(base)],
                         [(0x2a0f00,1),(0x2a0f5d,9),(0x5b583d,1),(0x5b58a0,3),
                          (0x5b58f0,3),(0x5b593b,1),(0x5b6300,0x1560)])
        for branch,target in ((0x2a0eff,0x2a0f5d),(0x2a0f60,0x2a0f55),
                              (0x5b583c,0x5b58a0),(0x5b593a,0x5b58f0)):
            self.assertEqual(trial[branch],0xd0)
            self.assertEqual(relative(trial,branch),target)
        self.assertEqual(trial[0x2a0f62:0x2a0f66],bytes.fromhex("5ca0655b"))
        self.assertEqual(trial[0x5b5800:0x5b583d],base[0x5b5800:0x5b583d])
        self.assertEqual(trial[0x5b5900:0x5b593b],base[0x5b5900:0x5b593b])
        for pc,end in m.yew.ash.forest_outcome.ITEMS:
            self.assertEqual(base[pc:end],trial[pc:end])
        reverse=[(pc,base[pc:pc+len(chunk)]) for pc,chunk in m.edits(base)]
        self.assertEqual(m.yew.join(trial,trial,reverse),base)

    @unittest.skipUnless((PAIR/"trial/dim/bb/sha256.txt").exists(),"requires Mesen comparison")
    def test_three_modes(self):
        result=m.verify(PAIR,m.CART.read_bytes(),(PAIR/"trial/test.sfc").read_bytes())
        self.assertEqual(result["frames"],17715)
        self.assertEqual(len(result["cases"]),18)
        self.assertEqual(sum(bool(c["speech"]) for c in result["cases"]),9)
        self.assertEqual([(c["start"],c["remaining"],c["speech"])for c in result["cases"] if c["slot"]=="C5"],
                         [(6,0,11201),(99,0,11201),(0,0,None)])
        self.assertEqual(sum(bool(c["interrupt"]) for c in result["cases"]),8)

    @unittest.skipUnless((PAIR/"trial/list/c5/sha256.txt").exists(),"requires active Hasten Time")
    def test_hasten_time_order_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for side in ("control","trial"):
                shutil.copytree(PAIR/side/"list/c5",Path(tmp)/side/"list/c5")
            path=Path(tmp)/"trial/list/c5/frames.bin"
            data=bytearray(path.read_bytes())
            data[(10577-10401)*m.STRIDE+0x500]^=1
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError,"RNG"):
                m.compare(Path(tmp),0xc5,"list")

    @unittest.skipUnless((PAIR/"trial/dim/c5/sha256.txt").exists(),"requires disabled Hasten Time")
    def test_unavailable_pixels_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            image=m.a.art.picture(PAIR/"trial/dim/c5/command.png")
            image.putpixel((96,31),(156,)*3)
            image.save(d/"command.png")
            with self.assertRaisesRegex(ValueError,"disabled"):
                m.draw(PAIR/"control/dim/c5",d,0xc5,True,False)

    @unittest.skipUnless((PAIR/"trial/c0/sha256.txt").exists() and (m.ROOT/"forest/6/image.sha256").exists(),
                         "requires previous spell and unrelated route comparisons")
    def test_prior(self):
        self.assertEqual(m.verify_follow(m.ROOT),
                         dict(army=18347,items=54517,screens=104,previous_spells=14000))


if __name__=="__main__":
    unittest.main()
