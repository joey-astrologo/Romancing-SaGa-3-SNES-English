"""Keep character creation independent of the field and startup profile readers."""
import struct
import unittest

from tools import creation_labels as creation, regression as r, shop_prompts


class CreationLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent=bytearray(r.rom_bytes())
        reader=shop_prompts.assemble()
        parent[shop_prompts.CODE:shop_prompts.CODE+len(reader)]=reader
        cls.parent=bytes(parent)
        cls.trial=creation.apply(cls.parent)

    def test_local_call_and_timing(self):
        self.assertEqual(creation.edits(self.parent)[:2],[
            (0x52A12,bytes.fromhex("08 DA A2 C3 00 CA D0 FD A2 20 1B 4C 6C F9")),
            (0x5973D,bytes.fromhex("20 12 2A"))])
        self.assertEqual(self.trial[0x5971B:0x5973D],self.parent[0x5971B:0x5973D])
        self.assertEqual(self.trial[0x59740:0x60000],self.parent[0x59740:0x60000])
        self.assertEqual(self.trial[0x3DFBCF:0x3DFBE0],self.parent[0x3DFBCF:0x3DFBE0])
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)

    def test_fixed_cells_match_bold(self):
        table=struct.unpack_from("<17H",self.trial,creation.TABLE)
        self.assertEqual([i for i,v in enumerate(table) if not v],[9,10,11])
        self.assertEqual(len(set(table)-{0}),9)
        expected=creation.expected_buffer()
        self.assertEqual(len(expected),0x440)
        self.assertEqual(expected[1::2],bytes(0x220))
        for i,address in enumerate(table):
            pos=0x160000+address
            glyph=self.trial[pos:pos+32] if address else bytes(32)
            self.assertEqual(glyph,expected[64*i:64*(i+1):2])

    def test_reject_source_reader_or_storage_drift(self):
        for pos in (creation.CALL,creation.POINTER,creation.SOURCE,creation.STUB,creation.STUB+13,
                    creation.DATA,creation.TABLE,0x5F96C):
            changed=bytearray(self.parent)
            changed[pos]^=1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                creation.edits(changed)
