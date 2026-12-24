"""The new event address must not leak into the standard cartridge."""
import unittest

from tools import juniper_bank as bank, juniper_build, juniper_columns, regression as r
from tools import rowan_build, rowan_columns, rowan_expansion, latest


class JuniperBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row=rowan_build.build()
        cls.base,cls.moved=bank.relocate(cls.row)

    def test_only_new_slot_and_script(self):
        self.assertEqual(r.sha(self.moved),"a03f5653bee16a436745543f1208e7933d450956ee6802bfd3da9987075e4de5")
        self.assertEqual(self.moved[bank.DEST:bank.DEST+643],self.base[bank.SOURCE:bank.SOURCE+643])
        self.assertEqual(self.moved[bank.ENTRY:bank.ENTRY+5],bytes.fromhex("0040428342"))
        last=0
        for start,n in ((0xffdc,4),(0x40ffdc,4),(bank.ENTRY,5),(bank.DEST,643)):
            self.assertEqual(self.moved[last:start],self.base[last:start])
            last=start+n
        self.assertEqual(self.moved[last:],self.base[last:])
        for pos in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(self.moved[pos:pos+2],"little"),sum(self.moved)&65535)
        with self.assertRaisesRegex(ValueError,"expanded Rowan"):
            bank.move(self.moved)

    def test_first_and_last_english_operands(self):
        blob=b"\x50\x00"+bytes(8188)+b"\x51\x00"
        self.assertEqual(len(blob),bank.LIMIT-bank.DEST)
        cart=bank.insert(self.base,blob,[bank.DEST+1,bank.LIMIT-1])
        self.assertEqual(cart[0x414800:0x414c00],b"\x01"+bytes(1022)+b"\x40")
        self.assertEqual(cart[0x414c00:0x415000],self.base[0x414c00:0x415000])
        for body,markers in [(b"",[]),(blob+b"x",[]),(blob,[bank.DEST]),(blob,[bank.DEST+2]),
                             (blob,[bank.LIMIT]),(blob,[bank.DEST+1]*2)]:
            with self.assertRaises(ValueError):
                bank.insert(self.base,body,markers)

    def test_reject_hook_and_asset_overflow(self):
        for edits in ([(bank.ENTRY,b"x")],[(0x4503ff,b"xx")],[(0x450940,b"x")],
                      [(0x2d97c4,b"\0"*4)],[(0x450200,b"xx"),(0x450201,b"x")]):
            with self.assertRaises(ValueError):
                bank.insert(self.base,b"x",[],edits=edits)
        row="10445 step 85A 44749F 7698 01 FC2D8E 2DF1 01 00 00 0309 0207 02"
        self.assertEqual(bank.mapped(row,"calls")[3:8],["44749F","7698","01","424220","4283"])
        with self.assertRaises(ValueError):
            bank.mapped(row.replace("2DF1","2DF0"),"calls")

    def test_juniper_column_reservation(self):
        packed=juniper_columns.build(self.row)
        a=juniper_columns.CODE
        self.assertEqual(packed[1][a:a+320],bytes([255])*320)
        self.assertFalse(any(int(d["offset"],16)<a+320 and int(d["offset"],16)+d["size"]>a
                             for d in packed[2]["spans"]))
        self.assertEqual(rowan_columns.decode(packed[1])[0],rowan_columns.decode(self.row[1])[0])
        self.assertEqual(r.sha(packed[1]),"ab10a2d892679f884aa38346e53f0529252a4997fefe9d7df59dbea35a3fbb22")
        patch=latest.ips(packed[1],packed[2]["spans"])
        self.assertEqual(latest.apply(packed[0],patch),packed[1])
        with self.assertRaisesRegex(ValueError,"Expected Rowan"):
            juniper_columns.build(packed)

    def test_mp_and_expansion(self):
        trial=juniper_build.build(self.row)
        expanded=juniper_build.expand(self.row,trial)
        self.assertEqual(expanded[bank.ENTRY:bank.ENTRY+5],bytes(5))
        self.assertEqual(self.row[4:],trial[4:])
        self.assertEqual(r.sha(self.row[1]),rowan_expansion.PARENT)

    def test_native_event_timing(self):
        from tools import event_direct, selector, name_entry
        padded,spans,moving=rowan_expansion.relocate(self.row,align_miss=True)
        original=self.base
        self.assertEqual(r.sha(padded),rowan_expansion.ALIGNED)
        self.assertEqual((spans,moving),rowan_expansion.relocate(self.row)[1:])
        first=selector.CODE
        machine=name_entry.assemble("event_direct",defines=("AlignMiss",))
        self.assertEqual(padded[first:first+len(machine)],machine)
        self.assertEqual(machine[45:51],bytes.fromhex("c220 eaea fa68"))
        for a,b in ((0,0xffdc),(0xffe0,first),(first+len(machine),0x40ffdc),(0x40ffe0,len(original))):
            self.assertEqual(original[a:b],padded[a:b])
        with self.assertRaises(ValueError):
            event_direct.install(original,self.row[4],{},align=True,align_miss=True)

    def test_faerie_stone(self):
        from tools import juniper_drop as drop, battle_brook
        b=drop.apply(self.base)
        self.assertEqual(drop.lines(),["You receive","Faerie Stone!"])
        self.assertEqual(b[drop.TILES:drop.TILES+352],battle_brook.tiles("Faerie Stone!",5,False))
        self.assertEqual(b[drop.HOOK:drop.HOOK+4],bytes.fromhex("5c002045"))
        for offset in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(b[offset:offset+2],"little"),sum(b)&65535)
        for bad in (b,self.row[1]):
            with self.assertRaises(ValueError):
                drop.apply(bad)

    def test_direct_dialogue_dispatch(self):
        from tools import juniper_checks, camp_juniper as c
        compiled=c.compile_event(self.row[0])
        blob,markers,_,names=compiled
        rows=[f"1000 858 {kind} {pc:06X} {blob[pc-bank.DEST]:02X}" for pc,kind in
              sorted([(p,"glyph") for p in markers]+[(p-2,"step") for p in names])]
        self.assertEqual(juniper_checks.check_draws(rows,compiled),(385,5))
        for bad in (rows[:-1],rows+rows[:1],rows[:339],rows[::-1],[rows[0][:-2]+"00",*rows[1:]]):
            with self.assertRaises(ValueError):
                juniper_checks.check_draws(bad,compiled)
