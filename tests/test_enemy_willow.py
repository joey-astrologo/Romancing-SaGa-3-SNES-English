"""Verify guarded actor hooks, existing Bold strips and visible panel bounds."""
import struct
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from tools import enemy_willow as w


class EnemyWillow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        control=bytearray(w.r.rom_bytes())
        for _,_,name,cells,pos,_ in w.target_cedar.TARGETS.values():
            data=w.target_cedar.tiles(name,cells)
            control[pos:pos+len(data)]=data
        cls.base=bytes(control)
        cls.trial=w.apply(cls.base)

    def test_only_enemy_hook_and_code(self):
        changes=w.edits(self.base)
        self.assertEqual([(p,len(d)) for p,d in changes],[(0x2C9E2,4),(0x3FFB04,211)])
        self.assertEqual(changes[0][1],bytes.fromhex("22 04 fb ff"))
        self.assertEqual(struct.unpack_from("<H",self.trial,0xFFDE)[0],sum(self.trial)&65535)
        # Both the shortened Naga path and all other actors still call the native drawer.
        code=changes[1][1]
        self.assertEqual(code.count(bytes.fromhex("22 da aa fe")),2)
        self.assertIn(bytes.fromhex("ca 86 aa e6 72 e6 72"),code)
        self.assertIn(bytes.fromhex("a2 69 07 ca d0 fd"),code)
        for octets in ("a2 bf 4f a0 cf ae a9 af 00 44 7e ea","a2 9f ff a0 df ae a9 bf 00 44 7e e1"):
            self.assertIn(bytes.fromhex(octets),code)

    def test_ordinary_actors_rejoin_the_original_loop(self):
        # The caller leaves A and X equal to $ac and $aa. FE:C22F reloads
        # both registers before use. Avoid a second source check after drawing.
        self.assertEqual(self.base[w.HOOK-6:w.HOOK],bytes.fromhex("68 85 ac fa 86 aa"))
        self.assertEqual(self.base[0x3EAAEE:0x3EAAF1],bytes.fromhex("20 2f c2"))
        code=w.edits(self.base)[1][1]
        self.assertEqual(code[:26],bytes.fromhex(
            "e0 f8 0e f0 15 e0 b0 12 f0 10 da 48 a5 1d 29 fb 85 1d a6 7e 86 72 5c ee aa fe"))
        for branch in (3,8):
            self.assertEqual(branch+2+code[branch+1],26)

    def test_guards(self):
        for p in (0x2C9A0,0x2C9E2,0x2C9E6,0x3EAADA,0x3EAB44,0x3D0EF8,0x3D12B7,
                  0x2A4E60,0x2A4FBF,0x21FE20,0x21FF9F,0x3FFB04,0x3FFBD6,0x3EC22F,0x3EC28A):
            with self.subTest(offset=hex(p)),self.assertRaises(ValueError):
                damaged=bytearray(self.base)
                damaged[p]^=1
                w.edits(damaged)

    def test_turn_timing(self):
        self.assertEqual([len(w.trace(k)) for k in ("6E6","A16")],[6,14])
        self.assertEqual(w.trace("6E6")[2:4],["9463 C2C9E2 FD0EF8 1504 0006 1597 73",
                                             "9464 C2C9E6 FD0EF8 1504 0006 1597 73"])
        self.assertEqual(w.trace("A16")[3],"9805 C2C9E6 FD12B0 1504 0007 15A6 A4")

    def test_vram_detects_late_and_neighbor_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"control",Path(tmp)/"trial"
            for role,value in ((a,1),(b,2)):
                folder=role/"menus6E6"
                folder.mkdir(parents=True)
                data=bytes([value])*1024
                for turn,start,upload,stop in ((1,8710,8721,8730),(3,9893,9903,9914)):
                    (folder/f"enemy-{turn}-output.bin").write_bytes(data)
                    for tick in range(start,stop+1):
                        frame=bytearray(65536)
                        if tick>=upload:
                            frame[0x6A00:0x6E00]=data
                        (folder/f"{tick}.bin").write_bytes(frame)
            self.assertEqual(w.verify_vram(a,b),43)
            panel=b/"menus6E6/8721.bin"
            good=panel.read_bytes()
            panel.write_bytes(bytes(65536))
            with self.assertRaises(ValueError):
                w.verify_vram(a,b)
            damaged=bytearray(good)
            damaged[0x6E00]=1
            panel.write_bytes(damaged)
            with self.assertRaises(ValueError):
                w.verify_vram(a,b)

    def test_screen_from_actual_tile_words(self):
        control=Image.new("RGB",(256,224))
        for key,width,pixels in (("6E6",41,211),("A16",72,372)):
            _,_,name,cells,offset,_=w.target_cedar.TARGETS[key]
            stride={"6E6":176,"A16":192}[key]
            shown=control.copy()
            for x in range(16*cells):
                for y in range(16):
                    if key=="A16" and x>=88:
                        # The half cell comes from duplicating a blank tile.
                        src=80+x%8
                    else:
                        src=x
                    pos=offset+stride*(y//8)+16+(src//8)*16+2*(y%8)
                    color=sum(((self.trial[pos+i]>>(7-src%8))&1)<<i for i in (0,1))
                    if color:
                        shown.putpixel((24+x,167+y),[(0,)*3,(222,)*3,(0,66,99),(24,)*3][color])
            info=w.verify_screen(control,shown,key,1)
            self.assertEqual((info["name"],info["width"],info["ink"]),(name,width,pixels))
            for point in ((23,167),(24,166),(25,167),(24+16*cells,182),(24,183)):
                with self.subTest(key=key,point=point),self.assertRaises(ValueError):
                    damaged=shown.copy()
                    damaged.putpixel(point,(255,0,255))
                    w.verify_screen(control,damaged,key,1,actions=True)
            shown.putpixel((32,8),(255,0,255))
            with self.assertRaises(ValueError):
                w.verify_screen(control,shown,key,1)
            self.assertEqual(info,w.verify_screen(control,shown,key,1,actions=True))
