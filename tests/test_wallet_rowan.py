"""Offline wallet threshold and replay guard checks."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools import regression as r, wallet_rowan as wallet


class Wallet(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual({k:wallet.outcome(*v) for k,v in wallet.CASES.items()},
                         {"ordinary":(176,"ordinary"),"below":(9999,"ordinary"),"exact":(10000,"ordinary"),
                          "over":(10000,"overflow"),"one-left":(10000,"overflow"),
                          "full":(10000,"overflow"),"zero":(10000,"none")})
        for balance in range(10001):
            self.assertEqual(wallet.outcome(balance,0),(balance,"none"))
        for amount in range(1,1001):
            self.assertEqual(wallet.outcome(10000-amount,amount),(10000,"ordinary"))
            self.assertEqual(wallet.outcome(10001-amount,amount),(10000,"overflow"))
        for balance,amount in ((-1,76),(10001,76),(100,1001),(100,-1),(0,True),(1.5,1)):
            with self.assertRaises(ValueError):
                wallet.outcome(balance,amount)

    def test_source_guards(self):
        rom=bytearray(r.rom_bytes())
        wallet.check_stock(rom)
        for pc in (0x2E1A2,0x2E1C9,0x2E1D1,0x2CFAA,0x2CFBD,0x3D9830,0x3D9AB0,0x3D9ABD):
            rom[pc]^=1
            with self.assertRaisesRegex(ValueError,"Wallet path changed"):
                wallet.check_stock(rom)
            rom[pc]^=1

    def test_fixture_confined_to_inputs(self):
        source=bytearray(131072)
        struct.pack_into("<H",source,0xf31a,100)
        struct.pack_into("<H",source,0x1487,76)
        for balance,payment in wallet.CASES.values():
            data=source.copy()
            struct.pack_into("<H",data,0xf31a,balance)
            struct.pack_into("<H",data,0x1487,payment)
            wallet.verify_input(source,data,balance,payment)
            for offset in (0,0x91a,0x9d7,0x1486,0x1489,0xf319,0xf31c,0xf31e,0x1ffff):
                data[offset]^=1
                with self.assertRaisesRegex(ValueError,"other work RAM"):
                    wallet.verify_input(source,data,balance,payment)
                data[offset]^=1
            with self.assertRaisesRegex(ValueError,"Wrong rooftop"):
                wallet.verify_input(source[:-1],data,balance,payment)

    def test_adjacent_tiles_and_screen(self):
        from PIL import Image
        with TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a",Path(tmp)/"b"
            a.mkdir()
            b.mkdir()
            expected=bytes(range(256))*8
            for folder in (a,b):
                (folder/"data.bin").write_bytes(expected)
                Image.new("RGB",(256,224)).save(folder/"frame.png")
            wallet.files_match(a,b,"data.bin",2048)
            image=wallet.compare_screen(a,b,"frame.png")
            for x,y in ((0,0),(31,31),(32,31),(32,47),(255,223)):
                changed=image.copy()
                changed.putpixel((x,y),(255,255,255))
                changed.save(b/"frame.png")
                with self.assertRaisesRegex(ValueError,"Changed screen"):
                    wallet.compare_screen(a,b,"frame.png")
            for i in (0,511,1023,1024,2047):
                changed=bytearray(expected)
                changed[i]^=1
                (b/"data.bin").write_bytes(changed)
                with self.assertRaisesRegex(ValueError,"Changed wallet data"):
                    wallet.files_match(a,b,"data.bin",2048)

    def test_zero_trace_has_no_ordinary_or_overflow_calls(self):
        def row(t,tag,cash,award=0):
            return f"{t} {tag} {cash} {award} 0 0 1F70 0900 7E 2000 0000 004F FD9A5E 0D16 0009 02 1"
        lines=[row(12404,"start",100)]
        lines.extend(row(t,"frame",100) for t in range(12405,12433))
        lines.extend([row(12432,"source",100,76),row(12432,"input",10000),row(12432,"C2E1D4",10000)])
        lines.extend(row(t,"frame",10000) for t in range(12433,12481))
        lines.append(row(12480,"end",10000))
        trace="\n".join(lines)
        self.assertEqual(wallet.verify_trace(trace,10000,0),12432)
        for a,b in (("12432 C2E1D4","12461 C2E1D4"),("12432 C2E1D4","12432 C2CF70"),
                    ("12432 C2E1D4","12432 C2CF11"),("12460 frame 10000","12460 frame 9999"),
                    ("12450 frame 10000 0 0","12450 frame 10000 0 1")):
            with self.subTest(change=b),self.assertRaises(ValueError):
                wallet.verify_trace(trace.replace(a,b),10000,0)
