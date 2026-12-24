"""Field-only status labels and the two native staging buffers."""
import struct
import unittest

from tools import status_panel as panel, regression as r


class StatusPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=r.rom_bytes()
        cls.image=panel.apply(cls.base)

    def test_only_field_calls(self):
        self.assertEqual(panel.CALLS,(0x53C06,0x53C76))
        for pos,data in panel.edits(self.base):
            if pos in panel.CALLS:
                self.assertEqual(data,bytes.fromhex("20 45 2E"))
            else:
                self.assertEqual(self.base[pos:pos+len(data)],b"\xff"*len(data))
        self.assertEqual(self.base[0x5D209:0x5D670],self.image[0x5D209:0x5D670])
        self.assertEqual(struct.unpack_from("<H",self.image,0xffde)[0],sum(self.image)&65535)

    def test_titles_and_sex(self):
        names=panel.titles(self.base)
        self.assertEqual((len(names),len(set(names)),names[4]),(28,27,"Loanne Noble"))
        pointers={}
        for i,text in enumerate((*names,"M","F","?")):
            offset=10*i if i<28 else 280+4*(i-28)
            start,size=struct.unpack_from("<HH",self.image,panel.TABLE+offset)
            self.assertEqual(pointers.setdefault(text,start),start)
            header=panel.tiles(text,8 if i<28 else 2)
            actual=self.image[0x3D0000+start:0x3D0000+start+size]
            self.assertEqual(actual.ljust(len(header)//2,b"\0"),header[::2])

    def test_layout_and_graphics(self):
        at,cell=panel.LAYOUT,0
        for x,y,n,text in panel.FIELDS:
            self.assertEqual(self.image[at:at+3],bytes((x,y,n)))
            self.assertEqual(struct.unpack_from(f"<{n}H",self.image,at+3),
                             tuple(0x228+4*(cell+i) for i in range(n)))
            start=panel.DATA+cell*32
            self.assertEqual(self.image[start:start+32*n],panel.tiles(text,n)[::2])
            cell+=n
            at+=3+2*n
        self.assertEqual((self.image[at],cell),(255,38))

    def test_reject_drift(self):
        for pos in (*panel.CALLS,panel.SHIM,panel.CODE,panel.TABLE,panel.DATA,panel.LAYOUT,
                    0x3D1C80,0x3DB830,0x5D209,0x5D84E,0x5F955):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                panel.edits(bad)
        with self.assertRaises(ValueError):
            panel.pack(("Title",)*27)
        with self.assertRaises(ValueError):
            panel.pack(("W"*60,)*28)
