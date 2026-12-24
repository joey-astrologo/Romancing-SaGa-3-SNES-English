"""Verify the high-resolution selector uses the existing two upload lengths."""
import struct
import unittest

from tools import batch, creation_brook as opening, latin, regression as r


class CreationBrook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=r.rom_bytes()
        cls.image=opening.apply(cls.parent)

    def test_local_calls_and_timing(self):
        edits=opening.edits(self.parent)
        self.assertEqual(edits,sorted(edits))
        for (pos,data),(next_pos,_) in zip(edits,edits[1:]):
            self.assertLessEqual(pos+len(data),next_pos)
        for pc,target in ((0x58831,0xF380),(0x588BB,0xF390),(0x589A3,0xF3A0)):
            self.assertEqual(self.parent[pc:pc+5],bytes.fromhex("e2 20 20 03 de"))
            self.assertEqual(self.image[pc:pc+5],struct.pack("<BHBB",0x22,target,0xff,0xea))
        self.assertEqual(self.image[0x3FF3FC:0x3FF400],struct.pack("<HH",8,16))
        self.assertEqual(self.image[0x59C89:0x3FF380],self.parent[0x59C89:0x3FF380])
        self.assertEqual(self.image[0x3FF760:],self.parent[0x3FF760:])
        self.assertEqual(len(self.image),len(self.parent))
        self.assertEqual(struct.unpack_from("<H",self.image,0xffde)[0],sum(self.image)&65535)

    def test_both_pages_match_bold_at_map_indices(self):
        # Decode each referenced tile from both simulated uploads independently.
        first=self.image[0x3FF400:0x3FF620]
        second=first[:224]+self.image[0x3FF620:0x3FF760]
        self.assertEqual(len(first),544)
        self.assertEqual(len(second),544)
        self.assertEqual(first[:320],second[:320])
        def label(src,index,width,text,inset):
            tile=struct.unpack_from("<H",self.image,index)[0]
            self.assertEqual((tile-0x1A6)%4,0)
            offset=(tile-0x1A6)*8
            data=src[offset:offset+width*32]
            self.assertEqual(len(data),width*32)
            actual={(x,y) for y in range(16) for x in range(width*16)
                    if data[32*(x//16)+16*(y//8)+8*((x//8)%2)+y%8] & (128>>(x%8))}
            expected={(x-1+inset,y) for x,y in latin.compose(text,batch.FONT)[0]}
            self.assertEqual(actual,expected)
        for src in (first,second):
            for addr in (0x58848,0x58889,0x59C18):
                label(src,addr,3,"Male",4)
            for addr in (0x5889D,0x589D8,0x59C22):
                label(src,addr,3,"Female",0)
            label(src,0x58861,3,"Gender",0)
            label(src,0x59C87,1,"yr",4)
        label(first,0x588D2,7,"Select a gender.",14)
        label(second,0x588D2,7,"Select a character.",6)

    def test_guard_source_and_storage(self):
        for address in (0x58831,0x589A3,0x59C87,0x3DFAB7,0x3FF380,0x3FF3FE,0x3FF75F):
            changed=bytearray(self.parent)
            changed[address]^=1
            with self.subTest(address=address),self.assertRaises(ValueError):
                opening.edits(changed)
