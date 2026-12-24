"""Mastery-dependent skill labels in both item screens."""
from collections import Counter
import struct
import unittest

from tools import weapon_skill_audit as audit


class WeaponSkills(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not audit.CART.is_file():
            raise unittest.SkipTest("The private Inventory join is unavailable")
        cls.base=audit.CART.read_bytes()
        cls.image=audit.apply(cls.base)
        cls.groups=audit.weapons(cls.base)
        cls.skills=audit.records(cls.base)

    def test_native_weapons(self):
        self.assertEqual(Counter(map(len,self.groups.values())),{1:29,2:11})
        self.assertEqual({k for ids in self.groups.values() for k in ids},set(self.skills))
        self.assertEqual(sum(not x["existing"] for x in self.skills.values()),29)
        self.assertEqual(self.groups[47],(89,91))
        self.assertEqual(self.skills[89]["en"],"Quick Draw")
        self.assertEqual(self.skills[107]["en"],"Serpentsvard")
        self.assertEqual(self.skills[31]["slot"],32)

    def test_flags_gate_both_slots_in_order(self):
        for ids in self.groups.values():
            for subset in range(1<<len(ids)):
                on=[k for i,k in enumerate(ids) if subset&(1<<i)]
                self.assertEqual(audit.requested(ids,audit.flags(on)),on)
        self.assertEqual(audit.flags([31])[3],1)
        self.assertEqual(audit.flags([32])[4],128)
        self.assertEqual(audit.requested(self.groups[15],audit.flags([14])),[14])

    def test_complete_dispatch_and_alias_rejection(self):
        seen=set()
        for k in range(256):
            ptr=0x27c0+10*k
            for bank,lookup in ((0x5a0000,0x5a3dc0),(0x5b0000,0x5b0100)):
                location=lookup+(ptr&255)
                matched=struct.unpack_from("<H",self.image,location)[0]
                if matched!=ptr:
                    continue
                self.assertIn(k,self.skills)
                self.assertNotIn(k,seen)
                self.assertEqual(self.skills[k]["existing"],bank==0x5a0000)
                addr=bank+struct.unpack_from("<H",self.image,location+256)[0]
                expected=audit.shop_prompts.cell_data(self.skills[k]["en"],10,int(k==30))
                self.assertEqual(self.image[addr:addr+640:2],expected)
                self.assertEqual(self.image[addr+1:addr+640:2],bytes(320))
                seen.add(k)
        self.assertEqual(seen,set(self.skills))

    def test_isolated_changes_and_guards(self):
        self.assertEqual(audit.r.sha(self.image),audit.TRIAL)
        edits=audit.edits(self.base)
        self.assertEqual([(p,len(x)) for p,x in edits],[(0x5a00cc,4),(0x5b0000,0x4b80)])
        self.assertEqual(self.image[0x5a00cc:0x5a00d0],bytes.fromhex("5c00005b"))
        total=sum(self.image)&65535
        copy=bytearray(self.image)
        for p in (0xffdc,0x40ffdc):
            self.assertEqual(copy[p:p+4],struct.pack("<HH",total^65535,total))
            copy[p:p+4]=self.base[p:p+4]
        for p,x in edits:
            copy[p:p+len(x)]=self.base[p:p+len(x)]
        self.assertEqual(copy,self.base)
        with self.assertRaises(ValueError):
            audit.apply(self.image)
        copy[0x54977]^=1
        with self.assertRaises(ValueError):
            audit.weapons(copy)

    def test_saved_pairs(self):
        root=audit.ROOT/"paired"
        if not (root/"control/image.sha256").exists():
            self.skipTest("Paired private captures unavailable")
        report=audit.verify(root,self.base)
        self.assertEqual((report["events"],report["native"]),(691,78))
        self.assertEqual(report["cases"]["original"]["selected"],[104])
        for i in range(1,9):
            off,on=(report["cases"][f"bag0{p}-{i}"] for p in (5,6))
            self.assertEqual(off["selected"],[])
            self.assertEqual(on["selected"],[self.groups[on["item"]][1]])
