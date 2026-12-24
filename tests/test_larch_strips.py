"""Larch's full-width transfers, command reveals and frame-boundary cases."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import larch_strips as m


class LarchStrips(unittest.TestCase):
    def test_ids(self):
        earlier=m.yew.inventory.KNOWN | set(m.yew.ROWS) | set(m.parent.ROWS)
        self.assertEqual(set(m.ROWS),set(m.yew.inventory.IDS)-earlier-
                         {0xab,0xb0,0xbe,0xca,0xcb,0xcc,0xd1,0xd2})
        self.assertEqual(len(earlier|set(m.ROWS)),34)
        self.assertTrue(set(m.ROWS).isdisjoint(earlier))
        self.assertEqual(sum(w==8 for name,w,c in m.ROWS.values()),8)
        self.assertEqual(len(set(m.scroll_cases())),15)
        self.assertEqual(len(set(m.prior_cases())),18)

    def test_strips(self):
        for name,cells,cost in m.ROWS.values():
            with self.subTest(name=name):
                x0,mark,n=m.STRIPS[cells]
                blob=m.speech(name,cells)
                self.assertEqual(len(blob),n*2)
                points=set()
                for i in range(0,len(blob),2):
                    self.assertEqual(blob[i]^blob[i+1],255)
                    row,offset=divmod(i,n)
                    tile,y=divmod(offset,16)
                    for bit in range(8):
                        if blob[i] & (128>>bit):
                            points.add((x0+8*tile+bit,row*8+y//2))
                self.assertEqual(mark-max(x for x,y in points),4)
                ink=m.a.letters(name)
                dx=mark-4-max(x for x,y in ink)
                self.assertEqual(points,{(x+dx,y)for x,y in ink})
                self.assertLessEqual(max(x for x,y in ink)+34,{5:104,8:152,9:168,10:176}[cells])
        with self.assertRaisesRegex(ValueError,"Clipped"):
            m.speech("Shadow Servant",5)

    def test_other_images_rejected(self):
        with self.assertRaisesRegex(ValueError,"Larch magic"):
            m.edits(b"")

    @unittest.skipUnless(m.CART.is_file(),"requires Larch")
    def test_layout_and_rollback(self):
        base=m.CART.read_bytes()
        patches=m.edits(base)
        self.assertEqual([(pc,len(blob))for pc,blob in patches],
                         [(0x2a0eea,1),(0x2a0f66,6),(0x5b7aa5,2),(0x5b7db7,2),(0x5b9e00,13696)])
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual(base[m.CODE:0x5bf000],base[0x1b9e00:0x1bf000])
        self.assertEqual(trial[0x2a0ee9:0x2a0eeb],bytes.fromhex("d07b"))
        self.assertEqual(0x2a0eeb+trial[0x2a0eea],0x2a0f66)
        self.assertEqual(trial[0x2a0f66:0x2a0f6c],bytes.fromhex("90ef5c80a35b"))
        self.assertEqual(0x2a0f68+trial[0x2a0f67]-256,0x2a0f57)
        self.assertEqual(trial[0x2a0f57:0x2a0f5d],bytes.fromhex("68285c40e1ff"))
        self.assertEqual(trial[0x5b7aa4:0x5b7aa7],bytes.fromhex("4c009e"))
        self.assertEqual(trial[0x5b7db6:0x5b7db9],bytes.fromhex("4c40a0"))
        self.assertEqual(trial[0x5ba380:0x5ba383],bytes.fromhex("c90800"))
        reverse=[(pc,base[pc:pc+len(blob)])for pc,blob in patches]
        self.assertEqual(m.yew.yew.join(trial,trial,reverse),base)
        with self.assertRaisesRegex(ValueError,"Larch magic"):
            m.edits(trial)

    @unittest.skipUnless((m.PAIR/"trial/list/c8/sha256.txt").exists(),"requires Mesen")
    def test_39_pairs(self):
        result=m.verify(m.PAIR,m.CART.read_bytes(),(m.PAIR/"trial/test.sfc").read_bytes())
        self.assertEqual((result["frames"],result["brightness"],result["ppu_samples"]),(42384,61020,1359))
        rows=result["cases"]
        self.assertEqual(len(rows),39)
        self.assertEqual(sum(bool(x["speech"])for x in rows),17)
        changed={(x["scene"],x["slot"].lower()) for x in rows
                 if x["registers"]["stage"][0]!=x["registers"]["stage"][1]}
        self.assertEqual(changed,set(m.scroll_cases()))
        self.assertEqual({x["display"]["command"]for x in rows if x["slot"] in ("AE","AF","B9")},{10578})

    @unittest.skipUnless((m.PAIR/"trial/list/ae/sha256.txt").exists(),"requires Mesen")
    def test_late_vram_rejected(self):
        sub="list/ae"
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/sub
            shutil.copytree(m.PAIR/"trial"/sub,folder)
            file=folder/"layer.bin"
            buf=bytearray(file.read_bytes())
            pos=m.LAYER*(10578-10571)+0x1800
            buf[pos:pos+1024]=buf[pos-m.LAYER:pos+1024-m.LAYER]
            file.write_bytes(buf)
            with self.assertRaisesRegex(ValueError,"transfer frame"):
                m.visible(m.PAIR/"control"/sub,folder,5,False)

    @unittest.skipUnless((m.PAIR/"trial/dim/b6/sha256.txt").exists(),"requires Mesen")
    def test_changed_unblank_rejected(self):
        sub="dim/b6"
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"light.tsv"
            path.write_text((m.PAIR/"trial"/sub/"light.tsv").read_text().replace("0F 235 ","0F 236 ",1))
            with self.assertRaisesRegex(ValueError,"scanline"):
                m.brightness(m.PAIR/"control"/sub,Path(tmp))

    @unittest.skipUnless((m.PAIR/"scroll/trial/list/c4/sha256.txt").exists(),"requires HDMA probes")
    def test_panel_motion(self):
        self.assertEqual(m.verify_scroll(m.PAIR),154120)

    @unittest.skipUnless((m.PAIR/"trial/assisted/ba/sha256.txt").exists(),"requires prior routes")
    def test_prior_routes(self):
        self.assertEqual(m.verify_follow(m.PAIR),
                         dict(army=18347,items=54517,screens=104,previous_spells=36006,scroll_writes=154120))


if __name__=="__main__":
    unittest.main()
