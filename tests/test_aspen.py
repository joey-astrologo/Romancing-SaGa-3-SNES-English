"""Aspen ROM identity, victory fixtures, storage and export safety."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import aspen_build, aspen_cases, aspen_hp, aspen_preview, birch_build, brook_storage
from tools import latest, regression as r, relay_build, reward_willow


class Aspen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=birch_build.build()
        cls.trial=aspen_build.build(cls.parent)

    def test_integrated_build(self):
        _,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),"d040f1a5d406103f5252bf9ae3f67f778bac2f84eebdc0af74d7202b2b66cdff")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual((report["passages"],len(events),len(markers)),(116,52,1600))
        self.assertEqual(relay_build.capacity(self.trial),relay_build.capacity(self.parent))
        with self.assertRaises(ValueError):
            aspen_build.build(self.trial)

    def test_export_preserves_save_and_round_trips(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(latest,"DEST",Path(folder)):
            save=(Path(folder)/aspen_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"original")
            aspen_preview.publish(self.trial)
            data=(Path(folder)/aspen_preview.IPS).read_bytes()
            self.assertEqual(r.sha(data),"9f0eb7c5f5863858af4b0824f55b2d78130d0615d26ea3cbde40c206bfb90f91")
            self.assertEqual(latest.apply(self.trial[0],data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"original")

    def test_shared_glyphs(self):
        image=self.trial[1]
        self.assertEqual(image[aspen_hp.HOOK:aspen_hp.HOOK+4],bytes.fromhex("228ca8fd"))
        for row,(wp,hp) in enumerate(zip(reward_willow.strips(),aspen_hp.strips())):
            pos=aspen_hp.DATA+32*row
            self.assertEqual(wp[16:32]+image[pos:pos+32]+wp[64:224],hp)
            self.assertEqual(len(hp),208)

    def test_source_guards(self):
        for pos in (aspen_hp.HOOK,aspen_hp.ROUTINE,aspen_hp.DATA+63,0x3D9A10,0x3D9A5E,0x2F5C0A,0x2F5F00):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                image=bytearray(self.parent[1])
                image[pos]^=1
                aspen_hp.edits(image)

    def test_garuda_terminator_is_not_free_space(self):
        safe=brook_storage.candidates(self.parent,brook_storage.BIRCH)
        image=self.trial[1]
        self.assertEqual(image[0x2a89b:0x2a8a3],bytes.fromhex("bf4b39fec9fff010"))
        self.assertNotIn(0xff,image[0x3e394b:0x3e39ad:2])
        for pos in (0x3e39ad,0x3e3e99):
            self.assertFalse(any(lo<=pos<hi for lo,hi in safe))
            self.assertEqual(image[pos],0xff)
            changed=bytearray(image)
            changed[pos]=0x12
            with self.assertRaisesRegex(ValueError,"reserved data"):
                brook_storage.verify(Path("."),self.parent,(None,changed,self.trial[2]),brook_storage.BIRCH)

    def test_reserved_addresses(self):
        for pos in (0x3ff760,0x3ddfa0,0x23ffc0):
            image=bytearray(self.trial[1])
            image[pos]=0
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,"observed startup"):
                brook_storage.verify(Path("."),self.parent,(None,image,self.trial[2]),brook_storage.BIRCH)

    def test_packed_inventory_suppresses_even_a_matching_item(self):
        data=bytearray(0x46a)
        data[20:24]=bytes.fromhex("e703e703")
        data[0x32a:0x36a]=bytes([0xdc,1])+bytes([0x40,1])*31
        self.assertIsNone(aspen_cases.inventory("packed",data,data,[])["award"])
        with self.assertRaisesRegex(ValueError,"announcement"):
            aspen_cases.inventory("packed",data,data,[["11199","C2CEE6","","","","DC"]])
        for address in (0x32b,0x369,0x46a-1):
            after=data.copy()
            after[address]+=1
            with self.assertRaisesRegex(ValueError,"storage change"):
                aspen_cases.inventory("packed",data,after,[])

    def test_hp_draw_requires_the_real_gain_and_the_correct_frame(self):
        before=bytearray(0x46a)
        before[20:24]=bytes.fromhex("e003e003")
        after=before.copy()
        after[20:24]=bytes.fromhex("e103e103")
        after[0x32e:0x330]=bytes.fromhex("dc01")
        rows=[line.split() for line in (
            "11184 C2CD9E FD9A5E 0D15 0008 11 00 2280 03E0 03E1",
            "11185 C2CDA2 FD9A5E 0D15 0008 11 00 2280 03E0 03E1",
            "11195 C2E0BC FD9A5E 0D15 0008 DC",
            "11198 C2CEE6 FD9A72 0604 0005 DC",
            "11199 C2CEEA FD9A72 0604 0005 DC")]
        self.assertEqual(aspen_cases.inventory("hp",before,after,rows)["award"],0xdc)
        for index,value in ((0,"11186"),(2,"FD9A56"),(3,"0D16"),(4,"0009"),(9,"03E0")):
            changed=[row.copy() for row in rows]
            changed[1][index]=value
            with self.subTest(index=index),self.assertRaisesRegex(ValueError,"HP draw"):
                aspen_cases.inventory("hp",before,after,changed)
        after[22]=0xe0
        with self.assertRaisesRegex(ValueError,"HP update"):
            aspen_cases.inventory("hp",before,after,rows)
