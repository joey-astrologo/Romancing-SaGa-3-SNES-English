"""The three additional spell commands use their own assisted first turns."""
import unittest

from tools import ash_actions as x


class AshActions(unittest.TestCase):
    def test_input_guard(self):
        with self.assertRaisesRegex(ValueError,"Ash spell follow-up"):
            x.edits(b"")

    def test_tiles(self):
        self.assertEqual([name for _,_,name,_,_ in x.ROWS.values()],["Wind Dart","Air Slash","Libation"])
        for _,_,name,width,_ in x.ROWS.values():
            with self.subTest(name=name):
                strip=x.label(name,width)
                self.assertEqual(len(strip),width*64)
                self.assertEqual(strip[:16],bytes.fromhex("fc85fc86")*4)
                self.assertEqual(strip[:16],strip[32*width:32*width+16])
                data=x.bubble(name,width)
                start,mark,n=(128,218,192) if width==7 else (136,204,144)
                self.assertEqual(len(data),2*n)
                got=set()
                for i in range(0,len(data),2):
                    self.assertEqual(data[i]^data[i+1],255)
                    for bit in range(8):
                        if data[i]&(128>>bit):
                            got.add((start+(i%n//16)*8+bit,i//n*8+i%16//2))
                self.assertEqual(mark-max(i for i,y in got)-1,3)
                self.assertEqual(len(got),len(x.letters(name)))

    @unittest.skipUnless(x.CART.is_file(),"requires private Ash spell candidate")
    def test_guarded_edits(self):
        base=x.CART.read_bytes()
        edits=x.edits(base)
        self.assertEqual([(pos,len(data)) for pos,data in edits],
                         [(0x5b5086,8),(0x5b5384,8),(0x5b5800,0xaa0)])
        image=x.apply(base)
        self.assertEqual(x.r.sha(image),x.SHA)
        restored=bytearray(image)
        for pos,data in edits:
            self.assertEqual(image[pos:pos+len(data)],data)
            restored[pos:pos+len(data)]=base[pos:pos+len(data)]
        self.assertEqual(x.spells.parent.pine.join.banner.checksum(restored),base)
        with self.assertRaises(ValueError):
            x.apply(image)

    @unittest.skipUnless((x.ROOT/"proof/trial/c0/sha256.txt").is_file(),"requires private Mesen recordings")
    def test_paired(self):
        base=x.CART.read_bytes()
        info=x.verify(x.ROOT/"proof",base,x.apply(base))
        self.assertEqual(info["battle_frames"],14000)
        self.assertEqual([(row["pixels"],row["mp"],row["announcement"],row["victory"])
                          for row in info["spells"]],[(260,1,11386,11946),(234,1,11386,11946),(217,3,11559,12275)])

    @unittest.skipUnless((x.ROOT/"proof/trial/aa/speech.png").is_file(),"requires paired pixels")
    def test_cost_and_punctuation(self):
        old,new=[x.ROOT/"proof"/side/"aa" for side in ("control","trial")]
        before=x.art.picture(old/"speech.png")
        after=x.art.picture(new/"speech.png")
        after.putpixel((217,159),(24,)*3)
        with self.assertRaisesRegex(ValueError,"spacing"):
            x.announcement(before,after,"Wind Dart",7)
        before=x.art.picture(old/"command.png")
        after=x.art.picture(new/"command.png")
        after.paste((0,0,0),(184,15,240,23))
        with self.assertRaisesRegex(ValueError,"cost"):
            x.command(before,after,"Wind Dart",7)

    @unittest.skipUnless((x.ROOT/"forest/7/image.sha256").is_file(),"requires paired Snes9x evidence")
    def test_unrelated_routes(self):
        self.assertEqual(x.verify_follow(x.ROOT),dict(army=18347,items=54517,item_screens=104))


if __name__=="__main__":
    unittest.main()
