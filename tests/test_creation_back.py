"""Name entry must restore the same seven cells as initial roster entry."""
import struct
import unittest

from PIL import Image

from tools import creation_back as back,creation_brook as brook,regression as r


class RosterReturn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=brook.apply(r.rom_bytes())

    def test_both_header_sizes_and_exact_call(self):
        for base in (self.base,self.base*2):
            self.assertEqual(base[0x587FE:0x58803],bytes.fromhex("e2202003de"))
            self.assertEqual(back.edits(base),[(0x587FE,bytes.fromhex("2280f3ffea"))])
            image=back.apply(base)
            self.assertEqual(image[0x587FE:0x58803],image[0x58831:0x58836])
            self.assertEqual(image[0x587EB:0x587F7],image[0x5881E:0x5882A])
            original=bytearray(image)
            for pc in range(0xffdc,len(base),0x400000):
                total=sum(image)&65535
                self.assertEqual(struct.unpack_from("<HH",image,pc),(total^65535,total))
                original[pc:pc+4]=base[pc:pc+4]
            original[back.CALL:back.CALL+5]=base[back.CALL:back.CALL+5]
            self.assertEqual(original,base)
            with self.assertRaises(ValueError):
                back.apply(image)

    def test_reject_missing_tiles_or_changed_source(self):
        for index in (back.CALL,back.CALL-12,0x58831,0x589A3,brook.CODE,brook.DATA,brook.DATA+863):
            changed=bytearray(self.base)
            changed[index]^=1
            with self.assertRaises(ValueError):
                back.edits(bytes(changed))
        with self.assertRaises(ValueError):
            back.apply(self.base[:-1])

    def test_male_female_and_mixed_label_detection(self):
        data=brook.graphics()
        for scale in (1,2):
            for female in (False,True):
                pic=Image.new("RGB",(512,224*scale),"white")
                for x,y,offset in ((112,23,96*int(female)),(288,39,192),(384,39,96*int(female))):
                    for i,mask in enumerate(data[offset:offset+96]):
                        for bit in range(8):
                            if mask&(128>>bit):
                                for dy in range(scale):
                                    pic.putpixel((x+i//32*16+(i//8%2)*8+bit,
                                                  scale*(y+(i//16%2)*8+i%8)+dy),(8,8,8))
                back.labels(pic,female,scale)
                with self.assertRaises(ValueError):
                    back.labels(pic,not female,scale)
                pic.putpixel((288,39*scale),(8,8,8))
                with self.assertRaises(ValueError):
                    back.labels(pic,female,scale)
