"""The new switch runs the original numerical calculations in another bank."""
import struct
import unittest
from tools import atlas_build, direct_panel as panel


class DirectPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image = atlas_build.build()[1]
        cls.changes = dict(panel.edits(cls.image))

    def test_thunks_and_destinations(self):
        body = self.changes[panel.CODE]
        self.assertEqual(self.changes[panel.CALL],b"\x20\x70\x2e")
        self.assertEqual(self.changes[panel.SHIM][15],0x6B)
        for pc in panel.CALLS+panel.HEADER:
            start = pc-0xD209
            op,addr = struct.unpack_from("<BH",body,start)
            self.assertEqual(op,0x20)
            p = addr-(panel.CODE&65535)
            if pc in panel.HEADER:
                self.assertEqual(body[p:p+5],bytes.fromhex("22 b0 9c fd 60"))
            else:
                target = struct.unpack_from("<H",self.image,pc+0x50001)[0]
                self.assertEqual(struct.unpack_from("<BBHBHBHBB",body,p),
                                 (0x4b,0xf4,addr+10,0xf4,0x2e7e,0x5c,target,0xc5,0x60))
        self.assertEqual(body[0xD5DF-0xD209:0xD5DF-0xD209+8],
                         bytes.fromhex("a2 00 00 86 10 4c")+struct.pack("<H",panel.relocated(0xD62B)&65535))

    def test_retain_numerical_code(self):
        body = self.changes[panel.CODE]
        source = self.image[panel.ORIGIN:panel.END]
        skips = {pc-0xd209+k for pc in panel.CALLS+panel.HEADER for k in (1,2)}
        skips.update(range(0xd5df-0xd209,0xd62b-0xd209))
        for i,value in enumerate(source[:-1]):
            if i not in skips:
                self.assertEqual(body[i],value,hex(panel.ORIGIN+i))

    def test_reject_unknown_parent(self):
        for pos in (panel.ORIGIN,panel.END-1,*self.changes):
            image = bytearray(self.image)
            image[pos] ^= 1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                panel.edits(image)
