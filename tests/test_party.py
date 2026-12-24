"""Control flow for the inventory check and equipment transfer."""
import unittest

from tools import party_check, regression as r, sfc, windows as w


class PartyCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}

    def test_inventory_branch(self):
        for n,pc,item,found,missing in ((0x0A4,0x3A3237,7,0x4E,0x2A),
                                        (0x5C5,0x3B95B2,0xF0,0x2E2E,0x33)):
            ops = w.decode(self.rom,*self.bounds[n])
            self.assertEqual(ops[pc],w.Op(pc,0x4F0F,(item,)))
            self.assertEqual(ops[pc].successors(),(pc+3,pc+5))
            self.assertEqual((ops[pc+3].code,ops[pc+5].code),(found,missing))
            self.assertEqual(self.rom[slice(*self.bounds[n])],b"".join(op.encode() for op in ops.values()))

    def test_equipment_transfer(self):
        program = w.Program(self.rom,self.bounds)
        for n,pc,following in ((0x756,0x3BF9C9,0x11),(0xA20,0x3C9131,0x40)):
            program.analyze(n)
            self.assertIn(pc,program.starts)
            ops = program.event(n if n==0x756 else 0xA21)
            op = ops[pc]
            self.assertEqual(op,w.Op(pc,0x4F51,(9,)))
            self.assertEqual(op.successors(),(pc+3,))
            self.assertEqual(ops[pc+3].code,following)
            state = w.State(1,1,(w.Window(9,3),w.Window(9,3,3,1,2)))
            self.assertEqual(state.step(self.rom,op),state)

    def test_item_slot_can_transfer_to_another_event(self):
        data = bytes.fromhex("4F 0F 07 00 95 2E")
        ops = w.decode(data,0,len(data))
        self.assertEqual(ops[3],w.Op(3,w.DEST,(0x95,)))
        for raw in ("4F 0F","4F 51","4F 0F 07 00 95","4F 0F 07 4F 51 09 2E"):
            bad = bytes.fromhex(raw)
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                w.decode(bad,0,len(bad))


class Inventory(unittest.TestCase):
    def test_reward_exactly_once(self):
        data = bytearray(330)
        data[0:2] = bytes((1,7))
        reward = data.copy()
        reward[14:16] = b"\xf0\x01"
        party_check.check_items("reward",data,data,reward)
        party_check.check_items("owned",reward,reward,reward)
        duplicate = reward.copy()
        duplicate[15] = 2
        for key,start,end in (("reward",data,data),("owned",reward,duplicate),
                              ("reward",data,duplicate)):
            with self.assertRaisesRegex(ValueError,"final inventory"):
                party_check.check_items(key,start,start,end)

    def test_no_inventory_write_during_search(self):
        data = bytearray(330)
        data[0:2] = bytes((1,7))
        data[9] = 7
        party_check.check_items("crystal",data,data,None)
        changed = data.copy()
        changed[9] = 0xFF
        with self.assertRaisesRegex(ValueError,"during item"):
            party_check.check_items("crystal",data,changed,None)

    def test_full_inventory_and_storage_limit(self):
        before = bytearray(330)
        before[:12] = bytes.fromhex("01 09 07 14 14 FF FF FF FF 07 07 02")
        before[12:74] = b"\x40\x01"*31
        before[94] = 98
        after = before.copy()
        after[2:10] = b"\xff"*8
        after[11],after[94] = 4,99
        party_check.check_items("full",before,after,None)
        for pos,value in ((94,100),(11,3),(2,7),(329,1)):
            corrupted = after.copy()
            corrupted[pos] = value
            with self.assertRaisesRegex(ValueError,"during item"):
                party_check.check_items("full",before,corrupted,None)
