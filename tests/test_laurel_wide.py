"""Coverage, pixel spacing, cartridge isolation and paired emulator guards."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import laurel_wide as m


class LaurelWide(unittest.TestCase):
    def test_all_42_distinct_slots(self):
        h=m.parent
        covered=(set(h.parent.ROWS)|set(h.parent.parent.ROWS)|set(h.short.yew.ROWS)
                 |h.short.yew.inventory.KNOWN|set(h.short.ROWS))
        self.assertEqual(len(covered),36)
        self.assertEqual(set(m.ROWS),set(range(0xaa,0xd4))-covered)
        self.assertEqual([row[-1]for row in m.ROWS.values()],[18,9,7,11,2,3])

    def test_pixels_and_native_mark(self):
        expected=[(10,10),(8,9),(10,10),(4,4),(9,9),(10,10)]
        for (name,prior,width,_),margin in zip(m.ROWS.values(),expected):
            self.assertGreater(width,prior)
            self.assertEqual(len(m.a.label(name,width)),64*width)
            blob=m.speech(name,width)
            first,_,n=m.STRIPS[width]
            self.assertEqual(len(blob),2*n)
            dots=set()
            for i in range(0,len(blob),2):
                self.assertEqual(blob[i]^blob[i+1],255)
                row,off=divmod(i,n)
                tile,y=divmod(off,16)
                for j in range(8):
                    if blob[i]&(128>>j):
                        dots.add((first+8*tile+j,8*row+y//2))
            x=max(x for x,y in dots)
            mark={(x,y)for y in (3,4,5,6,7,8,9,11,12)}
            self.assertEqual(mark,{point for point in dots if point[0]==x})
            ink=dots-mark
            self.assertEqual(x-max(i for i,j in ink),4)
            left,right=m.PAPER[width]
            self.assertEqual((min(i for i,j in ink)-left,right-x),margin)
            text=m.a.letters(name)
            self.assertEqual(ink,{(i+x-4-max(a for a,b in text),j)for i,j in text})
        with self.assertRaisesRegex(ValueError,"outside speech"):
            m.speech("Dragon's Descent",4)

    def test_unreviewed_source(self):
        with self.assertRaisesRegex(ValueError,"Expected"):
            m.edits(b"")

    @unittest.skipUnless(m.CART.exists(),"requires local centered parent")
    def test_isolated_reversible_image(self):
        src=m.CART.read_bytes()
        changes=m.edits(src)
        dst=m.parent.short.yew.yew.join(src,src,changes)
        self.assertEqual(m.r.sha(dst),m.SHA)
        self.assertEqual(src[m.CODE:0x5bf000],src[0x1bda80:0x1bf000])
        self.assertEqual(dst[0x3fe140:0x3fe200],src[0x3fe140:0x3fe200])
        self.assertEqual(0x2a0f62+dst[0x2a0f61],0x2a0f73)
        self.assertEqual(0x2a0f68+dst[0x2a0f67],0x2a0f6c)
        self.assertEqual(0x2a0fe0+dst[0x2a0fdf]-256,0x2a0fc9)
        self.assertEqual(dst[0x2a0f73:0x2a0f77],bytes.fromhex("5c00de5b"))
        self.assertEqual(dst[0x2a0f7b:0x2a0f7f],bytes.fromhex("5c46e1ff"))
        self.assertEqual(dst[0x10000:0x50000],src[0x10000:0x50000])
        self.assertEqual(dst[0x540000:0x558000],src[0x540000:0x558000])
        self.assertEqual(dst[0x5d0000:0x5e0000],src[0x5d0000:0x5e0000])
        restore=[(p,src[p:p+len(v)])for p,v in changes]
        self.assertEqual(m.parent.short.yew.yew.join(dst,dst,restore),src)
        with self.assertRaisesRegex(ValueError,"Expected"):
            m.apply(dst)

    @unittest.skipUnless((m.PAIR/"trial/list/d2/sha256.txt").exists(),"requires Mesen captures")
    def test_eighteen_pairs(self):
        result=m.verify(m.PAIR,m.CART.read_bytes(),(m.PAIR/"trial/test.sfc").read_bytes())
        self.assertEqual((len(result["cases"]),result["frames"],result["layers"],result["brightness"]),
                         (18,19610,612,31559))
        casts=[row for row in result["cases"] if row["speech"]]
        self.assertEqual(len(casts),7)
        self.assertEqual([(row["slot"],row["mp"])for row in casts if row["scene"]=="list"],
                         [("D2",[6,3])])
        self.assertEqual([row["mp"][1] for row in casts if row["scene"]=="assisted"],[81,90,92,88,97,96])

    @unittest.skipUnless((m.PAIR/"trial/assisted/b0/sha256.txt").exists(),"requires Mesen captures")
    def test_wrong_scanout_and_state_rejected(self):
        with tempfile.TemporaryDirectory()as tmp:
            root=Path(tmp)
            for side in ("control","trial"):
                folder=side+"/assisted/b0"
                shutil.copytree(m.PAIR/folder,root/folder)
            for name,pattern in (("frames.bin","actors"),("layer.bin","VRAM")):
                path=root/"trial/assisted/b0"/name
                old=path.read_bytes()
                path.write_bytes(old[:-1]+bytes([old[-1]^1]))
                with self.assertRaisesRegex(ValueError,pattern):
                    m.compare(root,0xb0,"assisted")
                path.write_bytes(old)

    @unittest.skipUnless((m.PAIR/"trial/c0/sha256.txt").exists(),"requires route evidence")
    def test_follow(self):
        self.assertEqual(m.verify_follow(m.PAIR),dict(army=18347,items=54517,screens=104,water=2800))
