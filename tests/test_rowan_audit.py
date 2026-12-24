"""Exercise the native limits independently of the proposed English edits."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import rowan_audit as audit, rowan_wallet_relay as relay


class NativeRecords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock=audit.r.rom_bytes()

    def test_inventory(self):
        result=audit.audit(self.stock)
        self.assertEqual(result["battle"],dict(skills=224,action_rows=66,secondary_rows=9,
                         enemy_candidates=48,encounters=256,selectors=[0,1,2,3,5,6,7],
                         skill_help=256,placeholders=[109,129,166,169]))
        self.assertEqual(result["graphics"],dict(maps=11,cells=11264,scenarios=30,
                         animations=40,frames=157,protected_bytes=57344))
        self.assertEqual(result["sprites"],dict(layouts=320,primary=115,secondary=120,tiles=12543))
        self.assertEqual(result["transfers"],dict(audio_records=174,packed_records=64))

    def test_all_native_bounds_fail_closed(self):
        data=bytearray(self.stock)
        with patch.object(audit.r,"rom_bytes",return_value=self.stock):
            with self.assertRaises(ValueError):
                audit.audit(data[:-1])
            for start,end in audit.GUARDS:
                for pos in (start,end-1):
                    data[pos]^=1
                    with self.subTest(pc=pos),self.assertRaisesRegex(ValueError,f"{pos+0xc00000:06X}"):
                        audit.audit(data)
                    data[pos]^=1
            # All six old slots touched protected regions, including the
            # previously missed final category and high FF in a word.
            for pos,n in relay.SOURCES:
                data[pos]^=1
                with self.subTest(pc=pos),self.assertRaises(ValueError):
                    audit.audit(data)
                data[pos]^=1
            for pos in (0x3e8c3a,0x3e915a,0x3e91cd,0x3e9fb9,0x2ee000,
                        0x24ff32,0x25fcdd,0x26936f,0x27fde0,0x37ffd7,0xce9bc):
                data[pos]^=1
            self.assertEqual(audit.audit(data),audit.audit(self.stock))

    def test_map_usage(self):
        data=bytearray(self.stock)
        for pos,n in ((0x2e3700,131),(0x2e37e2,40)):
            data[pos:pos+n]=bytes(n)
        self.assertEqual(audit.map_damage(data,self.stock),[0]*11)
        for pos,n in ((0x2e3a00,128),(0x2e3c00,128),(0x2e6580,64),(0x2e6780,64)):
            data[pos:pos+n]=bytes(n)
        self.assertEqual(audit.map_damage(data,self.stock),[0]*4+[28]+[0]*6)
        for malformed in (b"\x00",b"\xff",b"\x7f\xff"*8,b"\x7f\xff"*9):
            with self.assertRaises(ValueError):
                audit.plane(malformed,0,len(malformed))

    def test_record_validation(self):
        data=bytearray(self.stock)
        for func,pos in ((audit.battle,0x3e3a4c),(audit.battle,0x3e675c),
                         (audit.battle,0x3e9fb7),(audit.battle,0x3e8159),
                         (audit.graphics,0x2fcc01),(audit.transfers,0x37ffd6),
                         (audit.transfers,0xce195),(audit.sprites,0x26d004)):
            data[pos]^=1
            with self.subTest(pc=pos),self.assertRaises(ValueError):
                func(data)
            data[pos]^=1
        for raw in (b"\0\0",b"\0!",b"\0",b"\0 \0",b"\1"):
            with self.assertRaises(ValueError):
                audit.stream_tiles(b"\1\1"+raw,0,2+len(raw))
        self.assertEqual(audit.stream_tiles(b"\1\1\0 ",0,4),1)

    def test_relocated_zero_trace(self):
        original="12468 frame 10000 0 0 0 1F62 1C00 00 687C\n12471 frame 10000 0 0 0 1F64 1C00 00 68AC\n"
        updated=original.replace("1F62","1F64").replace("68AC","6812")
        with tempfile.TemporaryDirectory() as folder:
            a,b=Path(folder)/"a",Path(folder)/"b"
            a.mkdir()
            b.mkdir()
            (a/"wallet.tsv").write_text(original)
            (b/"wallet.tsv").write_text(updated)
            relay.zero_trace(a,b)
            for text in (original,updated.replace("6812","6813"),updated.replace("10000","0")):
                (b/"wallet.tsv").write_text(text)
                with self.assertRaises(ValueError):
                    relay.zero_trace(a,b)
        self.assertEqual(set(relay.IRQ),set(relay.wallet_english.CASES))
        self.assertNotEqual(relay.IRQ["zero"],relay.wallet_english.IRQ["zero"])
