"""Regression checks for the ten longer spell strips on the isolated Yew follow-up."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import larch_magic as m


class LarchMagic(unittest.TestCase):
    def test_other_builds_rejected(self):
        with self.assertRaisesRegex(ValueError,"Yew magic"):
            m.edits(b"")

    def test_coverage(self):
        ids=set(m.ROWS)
        previous=m.parent.inventory.KNOWN|set(m.parent.ROWS)
        self.assertTrue(ids.isdisjoint(previous))
        self.assertEqual(len(ids|previous),21)
        self.assertEqual({k for k,(_,w,_) in m.ROWS.items() if w==7},{0xad,0xbd,0xc7,0xcf})
        self.assertEqual({k for k,(_,w,_) in m.ROWS.items() if w==6},{0xb5,0xb7,0xbc,0xc6,0xc9,0xce})
        self.assertEqual({k for k,(_,_,mp) in m.ROWS.items() if mp>6},{0xb7,0xc9})

    def test_all_strips(self):
        for name,width,_ in m.ROWS.values():
            with self.subTest(name=name):
                first,mark,n=m.STRIPS[width]
                blob=m.speech(name,width)
                self.assertEqual(len(blob),n*2)
                self.assertEqual(len(m.a.label(name,width)),width*64)
                # Decode the staged words independently, including the background.
                painted=set()
                for tile in range(len(blob)//16):
                    row,col=divmod(tile,n//16)
                    for y in range(8):
                        p=tile*16+y*2
                        self.assertEqual(blob[p]^blob[p+1],255)
                        for x in range(8):
                            if blob[p]&(128>>x):
                                painted.add((first+col*8+x,row*8+y))
                edge=max(x for x,y in painted)
                self.assertEqual(mark-edge-1,3)
                ink=m.a.letters(name)
                dx=edge-max(x for x,y in ink)
                self.assertEqual(painted,{(x+dx,y) for x,y in ink})
                if width==7:
                    self.assertEqual(first+n//2,232)
                    self.assertTrue(all(x<224 for x,y in painted))
        with self.assertRaisesRegex(ValueError,"Clipped"):
            m.speech("Binding Thorns",6)

    @unittest.skipUnless(m.CART.is_file(),"requires the private Yew magic image")
    def test_rollback_and_guards(self):
        base=m.CART.read_bytes()
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        patches=m.edits(base)
        self.assertEqual([(pc,len(chunk)) for pc,chunk in patches],
                         [(0x5b63fd,2),(0x5b6577,2),(0x5b7900,9408)])
        self.assertEqual(trial[0x5b63fc:0x5b63ff],bytes.fromhex("4c0079"))
        self.assertEqual(trial[0x5b6576:0x5b6579],bytes.fromhex("4c407b"))
        self.assertEqual(base[0x5b7900:0x5b9dc0],base[0x1b7900:0x1b9dc0])
        self.assertEqual(trial[0x2a0ee0:0x2a0f80],base[0x2a0ee0:0x2a0f80])
        reverse=[(pc,base[pc:pc+len(chunk)]) for pc,chunk in patches]
        self.assertEqual(m.parent.yew.join(trial,trial,reverse),base)
        with self.assertRaisesRegex(ValueError,"Yew magic"):
            m.edits(trial)

    @unittest.skipUnless((m.ROOT/"trial/list/ce/sha256.txt").is_file(),"requires Mesen")
    def test_replays(self):
        info=m.verify(m.ROOT,m.CART.read_bytes(),(m.ROOT/"trial/test.sfc").read_bytes())
        self.assertEqual(info["frames"],28944)
        self.assertEqual(len(info["cases"]),30)
        self.assertEqual(sum(bool(c["speech"]) for c in info["cases"]),16)
        self.assertFalse(any(c["interrupt"] for c in info["cases"]))
        self.assertEqual([(c["remaining"],c["speech"])for c in info["cases"] if c["slot"]=="B7"],
                         [(6,None),(83,11644),(0,None)])

    @unittest.skipUnless((m.ROOT/"trial/list/ad/sha256.txt").is_file(),"requires Mesen")
    def test_dirty_extra_tile_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            shutil.copytree(m.ROOT/"trial/list/ad",d/"trial")
            p=d/"trial/C2CC1E.bin"
            data=bytearray(p.read_bytes())
            data[0x2900+192]^=0x80
            p.write_bytes(data)
            with self.assertRaisesRegex(ValueError,"Stray battle tiles"):
                m.draw(m.ROOT/"control/list/ad",d/"trial",0xad,False,True)

    @unittest.skipUnless((m.ROOT/"trial/list/c9/sha256.txt").is_file(),"requires Mesen")
    def test_dim_and_random_cursor_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for side in ("control","trial"):
                shutil.copytree(m.ROOT/side/"list/c9",d/side/"list/c9")
            p=d/"trial/list/c9/frames.bin"
            data=bytearray(p.read_bytes())
            data[0x500]^=1
            p.write_bytes(data)
            with self.assertRaisesRegex(ValueError,"RNG"):
                m.compare(d,0xc9,"list")
            image=m.a.art.picture(d/"trial/list/c9/command.png")
            image.putpixel((96,31),(156,)*3)
            image.save(d/"trial/list/c9/command.png")
            with self.assertRaisesRegex(ValueError,"disabled"):
                m.draw(d/"control/list/c9",d/"trial/list/c9",0xc9,True,False)

    @unittest.skipUnless((m.ROOT/"trial/dim/ba/sha256.txt").is_file(),"requires extra routes")
    def test_follow(self):
        self.assertEqual(m.verify_follow(m.ROOT),dict(army=18347,items=54517,screens=104,previous_spells=31715))


if __name__=="__main__":
    unittest.main()
