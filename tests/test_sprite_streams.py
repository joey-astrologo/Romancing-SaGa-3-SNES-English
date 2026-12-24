"""Bound each original run and independently check both English popup sets."""
import unittest

from tools import popup_english, popup_status, regression as r, sprite_streams as s


class SpriteStreams(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=r.rom_bytes()
        cls.records=list(s.streams(cls.rom))
        cls.english=popup_english.build(cls.rom)
        cls.status=popup_status.build(cls.rom)

    def test_coverage(self):
        self.assertEqual([i for i,_,_,_ in self.records],list(range(256)))
        self.assertEqual(self.records[0][1],0x228300)
        self.assertEqual(self.records[-1][2],0x23f453)
        self.assertEqual([(i,c-b) for (i,_,b,_),(_,c,_,_) in zip(self.records,self.records[1:]) if b!=c],
                         [(0x63,2)])
        for i,start,end,width in self.records:
            with self.subTest(sprite=i):
                cursor,tiles=s.decode(self.rom,start,end,width)
                self.assertEqual(cursor,end)
                self.assertEqual(list(map(len,tiles)),[16 if i<64 else 24]*32)
                with self.assertRaises(ValueError):
                    s.decode(self.rom,start,end-1,width)
        report=s.audit(self.rom,self.rom)
        self.assertEqual((report["streams"],report["compressed"],report["expanded"]),(256,94545,180224))
        self.assertEqual(report["changed"],{})

    def test_exact_overlays(self):
        self.assertEqual(s.audit(self.rom,self.english)["approved"],["5F"])
        self.assertEqual(s.audit(self.rom,self.status)["approved"],["5D","5F"])
        blind=popup_status.RECORDS
        # Rebuild the four existing edits from their independently packed tiles.
        self.assertEqual(self.status[popup_english.START:popup_english.END],
                         self.english[popup_english.START:popup_english.END])
        for (start,n,_),tile in zip(blind,popup_status.artwork()):
            self.assertEqual(self.status[start:start+n],bytes([0,24])+popup_english.compress(tile))
        for pc in (popup_english.START,*[start for start,_,_ in blind]):
            bad=bytearray(self.status)
            bad[pc]^=1
            with self.subTest(offset=pc),self.assertRaises(ValueError):
                s.audit(self.rom,bad)

    def test_no_implicit_scratch_space(self):
        # The first rejected wallet allocation was live data in tile 19
        # of the A9 stream. A legal literal edit must be rejected too.
        start=0x2365db
        _,lo,hi,width=self.records[0xa9]
        self.assertEqual((lo,hi,width),(0x236444,0x23670f,24))
        self.assertEqual(self.rom[start:start+43],bytes([255])*43)
        for patch in (b"\xfe",b"\x00\x55"):
            bad=bytearray(self.status)
            bad[start:start+len(patch)]=patch
            with self.assertRaisesRegex(ValueError,"A9"):
                s.audit(self.rom,bad)
            info=s.audit(self.rom,bad,strict=False)
            self.assertEqual(list(info["changed"]),["A9"])
            self.assertEqual(info["changed"]["A9"]["error"] is None,patch==b"\xfe")
        for pc in (0x1aa99,0x1abc6,0x1abf8,s.TABLE,s.START-1):
            bad=bytearray(self.status)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                s.audit(self.rom,bad,strict=False)

    def test_malformed_streams(self):
        for size in (16,24):
            valid=bytes([0,size])*32
            self.assertEqual(s.decode(valid,0,64,size),(64,(bytes(size),)*32))
            for invalid in (b"\0\0",bytes([0,size+1]),bytes([1,0,size])):
                with self.assertRaisesRegex(ValueError,"Run exceeds"):
                    s.decode(invalid+valid,0,len(invalid)+64,size)
            for invalid in (valid[:-1],valid[:-2],valid[:-3]):
                with self.assertRaisesRegex(ValueError,"Missing tile"):
                    s.decode(invalid,0,len(invalid),size)
