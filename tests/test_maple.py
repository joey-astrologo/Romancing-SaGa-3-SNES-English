"""Pin Maple's cartridge, proportional names, palette update and expansion trial."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image
from tools import batch, brook_storage, cedar_build, event_bank, latin, latest, maple_build
from tools import maple_expansion, maple_names, maple_preview, party_maple, party_names
from tools import regression as r, relay_build, storage


class Maple(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=cedar_build.build()
        cls.trial=maple_build.build(cls.parent)

    def test_combined(self):
        rom,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),maple_build.MAPLE)
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["maple_parent"],maple_build.CEDAR)
        self.assertEqual((report["passages"],report["maple"],len(events),len(markers)),(114,60989,52,1541))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3075,largest=1536,spans=7,directory_slots=21,before_camp=155))
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(rom[a:b],image[a:b])

    def test_space_and_controls(self):
        safe=brook_storage.candidates(self.parent,maple_build.CEDAR)
        self.assertEqual((len(safe),sum(b-a for a,b in safe)),(69,11029))
        for module in maple_build.MODULES:
            control=maple_build.control(self.parent,self.trial,module)
            self.assertNotEqual(control,self.trial[1])
            for pos,data in module.edits(control):
                self.assertEqual(control[pos:pos+len(data)],self.parent[1][pos:pos+len(data)])
                self.assertEqual(self.trial[1][pos:pos+len(data)],data)
                if control[pos:pos+len(data)]==b"\xff"*len(data):
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in safe),hex(pos))
        for pos in (0x3ff760,0x399e48,0x3ddfa0):
            self.assertEqual(self.trial[1][pos],255)

    def test_export_preserves_save(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save=(Path(tmp)/maple_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"save")
            maple_preview.publish(self.trial)
            data=(Path(tmp)/maple_preview.IPS).read_bytes()
            self.assertEqual(r.sha(data),"69892a25da38e46253bfe2d794742768ce0e864776f691e645a97317accd8aee")
            self.assertEqual(latest.apply(self.trial[0],data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"save")

    def test_party_and_palette_guards(self):
        for pos in (party_names.CODE,party_maple.CODE,0x3ffc00,0x5ceee,0x5cef0,0x5e15d):
            image=bytearray(self.parent[1])
            image[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                party_maple.edits(image)
        image=self.trial[1]
        self.assertEqual(image[0x5cef0:0x5cef5],bytes.fromhex("22 a0 3b ef ea"))
        # The consumer sees the first byte only after all 16 colors and the terminator.
        self.assertIn(bytes.fromhex("e0 22 00 d0"),image[0x2f3ba0:0x2f3c80])
        self.assertIn(bytes.fromhex("a9 ff 9d de 3d a5 0a 8d de 3d a9 ff 28 6b"),image[0x2f3ba0:0x2f3c80])

    def test_interrupt_during_narrow_reload(self):
        colors="10BF00DE6BC6180000FF76F5553F535F429E2158623F035041987EF47D0E658848FF"
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/"palette"
            p.mkdir()
            (p/"sha256.txt").write_text(r.sha(self.trial[1]))
            (p/"initial.srm").write_bytes(r.fills()["FF"])
            writer=root/"trial/files/Iiiiiiii"
            writer.mkdir(parents=True)
            (writer/"final.srm").write_bytes(r.fills()["FF"])
            rows=["FF"+"00"*34,"FF"+colors[:44]+"00"*12,"90"+colors,"FF"+colors]
            for early in (False,True):
                if early:
                    rows[1]="90"+rows[1][2:]
                (p/"trace.tsv").write_text("0\tsram\t8192\n"+"".join(
                    f"{t}\tqueue\t{v}\n" for t,v in enumerate(rows,257))+"265\tdone\t265\n")
                if early:
                    with self.assertRaises(ValueError):
                        maple_names.verify_palette(root,self.trial[1])
                else:
                    maple_names.verify_palette(root,self.trial[1])

    def test_preview_position_and_color(self):
        screen=Image.new("RGB",(128,32),"white")
        ink,advance=latin.compose("Julian",batch.FONT)
        for points,offset,color in ((ink,-1,(8,8,8)),(latin.letter("A",batch.FONT)[0],advance-1,(0,0,255))):
            for x,y in points:
                for j in (0,1):
                    screen.putpixel((x+offset,2*y+j),color)
        maple_names.field(screen,0,0,"Julian","A")
        with self.assertRaises(ValueError):
            maple_names.field(screen,0,0,"JulianA")
        screen.putpixel((116,6),(0,0,255))
        with self.assertRaises(ValueError):
            maple_names.field(screen,0,0,"Julian","A")

    def test_pool(self):
        cart,spans,moving=maple_expansion.relocate(self.trial)
        self.assertEqual(r.sha(cart),"9e97e9e269b933ad1e510e54d5feff75e13166a7084e0274caa61331868bdb0f")
        self.assertEqual(len(cart),8388608)
        self.assertEqual((len(spans),len(moving),sum(b-a for a,b in spans.values())),(16,430,8037))
        self.assertEqual(set(maple_expansion.routes(self.trial)),set(maple_expansion.LIMITS))
        self.assertEqual(cart[0x216000:0x218000],b"\xff"*8192)
        # Copy only the occupied script bytes. The remaining 155 bytes
        # in the destination keep the mirrored cartridge data.
        self.assertEqual(cart[0x426000:0x427f65],self.trial[1][0x216000:0x217f65])
        self.assertEqual(cart[0x427f65:0x428000],self.trial[1][0x27f65:0x28000])
        with self.assertRaises(ValueError):
            event_bank.relocate(self.trial)
