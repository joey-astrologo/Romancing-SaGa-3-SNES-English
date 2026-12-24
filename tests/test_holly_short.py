"""Check the compact three-cell command and guarded, centered speech trial."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import holly_center as h, holly_short as s


class HollyShort(unittest.TestCase):
    def test_new_coverage(self):
        prior=set(h.parent.ROWS)|set(h.parent.parent.ROWS)|set(s.yew.ROWS)|s.yew.inventory.KNOWN
        self.assertEqual(len(prior|set(s.ROWS)),36)
        self.assertEqual(set(s.ROWS),{0xab,0xca})
        self.assertEqual(set(h.LABELS),{0xc3,0xb2})
        self.assertEqual(set(s.yew.inventory.IDS)-prior-set(s.ROWS),{0xb0,0xbe,0xcb,0xcc,0xd1,0xd2})

    def test_pixels(self):
        def unpack(data,n,x0):
            points=set()
            for i in range(0,len(data),2):
                self.assertEqual(data[i]^data[i+1],255)
                row,dx=divmod(i,n)
                tile,y=divmod(dx,16)
                for bit in range(8):
                    if data[i]&(128>>bit):
                        points.add((x0+tile*8+bit,row*8+y//2))
            return points
        for k,(paper,mark,_,_) in h.LABELS.items():
            name,width,_=h.parent.ROWS[k]
            start,old,n=h.parent.STRIPS[width]
            pixels=unpack(h.shift(k),n,start)
            before=unpack(h.parent.speech(name,width),n,start)
            self.assertEqual(pixels,{(x-23,y) for x,y in before})
            self.assertEqual(old-mark,23)
            self.assertEqual(min(x for x,y in pixels)-paper,40)
            self.assertEqual(mark-max(x for x,y in pixels),4)
        for name,cells,_ in s.ROWS.values():
            pixels=unpack(s.speech(name),112,152)
            self.assertEqual((min(x for x,y in pixels),max(x for x,y in pixels)),(165,200))
            self.assertEqual(len(h.a.label(name,cells)),192)
        with self.assertRaisesRegex(ValueError,"Clipped"):
            s.speech("Sparkling Mist")

    def test_unknown_base_rejected(self):
        for module in (s,h):
            with self.assertRaisesRegex(ValueError,"Expected"):
                module.edits(b"")

    @unittest.skipUnless(h.CART.exists(),"requires Larch Strips")
    def test_guards_and_reversal(self):
        orig=h.CART.read_bytes()
        short=s.apply(orig)
        trial=h.apply(short)
        self.assertEqual(h.r.sha(short),s.SHA)
        self.assertEqual(h.r.sha(trial),h.SHA)
        self.assertEqual(short[0x3fe5fc:0x3fe600],bytes.fromhex("5c00d45b"))
        self.assertEqual(0x3fe61f+short[0x3fe61e]-256,0x3fe5fc)
        self.assertEqual(orig[0x3fe5a0:0x3fe5fc],short[0x3fe5a0:0x3fe5fc])
        self.assertEqual(short[0x2cc1a:0x2cc3e],trial[0x2cc1a:0x2cc3e])
        self.assertEqual(orig[0x5bd400:0x5bf000],orig[0x1bd400:0x1bf000])
        for src,dst,module in ((orig,short,s),(short,trial,h)):
            restore=[(pc,src[pc:pc+len(b)]) for pc,b in module.edits(src)]
            self.assertEqual(s.yew.yew.join(dst,dst,restore),src)
            with self.assertRaisesRegex(ValueError,"Expected"):
                module.edits(dst)

    @unittest.skipUnless((h.ROOT/"trial/dim/ca/sha256.txt").exists(),"requires Mesen")
    def test_cases(self):
        report=h.verify(h.ROOT,h.CART.read_bytes(),(h.ROOT/"trial/test.sfc").read_bytes())
        self.assertEqual((len(report["cases"]),report["frames"],report["brightness"]),(12,12692,18151))
        self.assertEqual({c["slot"]:c["speech"] for c in report["cases"] if c["scene"]=="assisted"},
                         {"C3":11666,"B2":11645,"AB":11199,"CA":11199})
        self.assertEqual([c["mp"] for c in report["cases"] if c["slot"]=="CA"],[[6,6],[99,90],[0,0]])

    @unittest.skipUnless((h.ROOT/"trial/assisted/c3/sha256.txt").exists(),"requires Mesen")
    def test_preview_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            pic=h.a.art.picture(h.ROOT/"trial/assisted/c3/speech.png")
            pic.putpixel((105,152),(24,)*3)
            pic.save(d/"speech.png")
            with self.assertRaisesRegex(ValueError,"B"):
                h.placement(h.CART.parent/"assisted/c3",d,0xc3)

    @unittest.skipUnless((h.ROOT/"trial/assisted/b2/sha256.txt").exists(),"requires Mesen")
    def test_wrong_return_rejected(self):
        sub="trial/assisted/b2"
        with tempfile.TemporaryDirectory()as tmp:
            d=Path(tmp)
            shutil.copytree(h.ROOT/sub,d/sub)
            trace=d/sub/"tail.tsv"
            trace.write_text(trace.read_text().replace("E57F","E580"))
            with self.assertRaisesRegex(ValueError,"nested return"):
                h.compare(d,0xb2,"assisted")

    @unittest.skipUnless((h.ROOT/"trial/assisted/d2/sha256.txt").exists(),"requires prior routes")
    def test_follow(self):
        self.assertEqual(h.verify_follow(h.ROOT),dict(army=18347,items=54517,screens=104,other_short=5166,water=2800))


if __name__=="__main__":
    unittest.main()
