"""The third pool, overflow guards and expanded Monika code are trial-only."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools import aspen_expansion as exp, birch_build


class AspenExpansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trial=birch_build.build()
        cls.cart,cls.spans,cls.moving=exp.relocate(cls.trial)

    def test_disposable_layout(self):
        self.assertEqual(exp.r.sha(self.trial[1]),exp.PARENT)
        self.assertEqual(exp.r.sha(self.cart),"d3bf954e5c2a4321cd8b1601efb2826fb2cd461cfea3d7f226c041502dd12da6")
        self.assertEqual(len(self.cart),0x800000)
        self.assertEqual((len(self.spans),sum(hi-lo for lo,hi in self.spans.values()),len(self.moving)),
                         (47,24292,1536))
        self.assertEqual((len(exp.LIMITS),sum(n for _,n in exp.LIMITS.values())),(47,479))
        self.assertEqual(self.cart[0x2D5C00:0x2D8000],b"\xff"*0x2400)
        self.assertEqual(self.cart[0x445FBF:0x447FF3],self.trial[1][0x2D5FBF:0x2D7FF3])
        total=sum(self.cart)&65535
        for pos in (0xffdc,0x40ffdc):
            self.assertEqual(struct.unpack_from("<HH",self.cart,pos),(total^65535,total))

    def test_direct_destinations_and_cycle_option(self):
        rows={n:(lo,hi) for n,lo,hi in self.trial[4]}
        for n in range(3072):
            lo,hi=rows.get(n,(0,0))
            bank=0
            if n in rows:
                bank=0xc0+(lo>>16)
                if n in self.spans:
                    bank={0xe1:0x42,0xef:0x43,0xed:0x44}[bank]
            self.assertEqual(struct.unpack_from("<HBH",self.cart,0x410000+5*n),(lo&65535,bank,hi&65535))
        code=exp.name_entry.assemble("event_direct")
        self.assertEqual(self.cart[exp.selector.CODE:exp.selector.CODE+len(code)+1],code+b"\xff")
        padded=exp.relocate(self.trial,align=True)[0]
        self.assertEqual(exp.r.sha(padded),"7dd1582224ba2d5179c9d68507560e5e82c7ef241aad444e1dbb1a8ae0610326")

    def test_parent_and_mirror_failures(self):
        for pos in (0x418000,0x420000,0x445FBE,0x447FF3,0x45006D,0x4501C0,0x215B40,0x2F8800):
            damaged=bytearray(self.cart)
            damaged[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                exp.check_layout(self.trial[1],damaged)
        with self.assertRaises(ValueError):
            exp.relocate((self.trial[0],bytes(0x400000),*self.trial[2:]))
        for marker in (0xEF8801,0xEF8E00):
            with self.subTest(marker=hex(marker)),self.assertRaisesRegex(ValueError,"EF overflow"):
                exp.relocate((*self.trial[:5],set(self.trial[5])|{marker}))
        with self.assertRaisesRegex(ValueError,"marker manifest"):
            exp.relocate((*self.trial[:5],set(self.trial[5])-{min(self.trial[5])}))

    def test_guards_and_graphics(self):
        masks=exp.camp_guard.name_window.default_masks(" Monika",exp.camp_guard.batch.FONT,3)
        self.assertEqual(self.cart[0x450100:0x4501c0],masks)
        self.assertEqual(self.cart[0x2DCE80:0x2DCF40+192],b"\xff"*(192+192))
        self.assertEqual(self.cart[0x3A5B3C:0x3A5B40],bytes.fromhex("5c 00 00 45"))
        self.assertEqual(self.cart[0x450004],0x43)
        self.assertEqual(self.cart[0x450053:0x450057],bytes.fromhex("bf 00 01 45"))
        for pos in exp.GUARDS:
            self.assertEqual(self.cart[pos:pos+4],bytes.fromhex("c9 44 f0 04"))
        for pos in (0x2D9BBD,0x2DC5C7):
            self.assertEqual(self.cart[pos:pos+3],bytes.fromhex("c9 29 ed"))
        first=exp.asset_trace("default")
        self.assertEqual(len(first),208)
        self.assertEqual([int(row.split()[2],16) for row in first if " mask " in row],
                         list(range(0x450100,0x4501C0)))
        for name in ("custom","renamed"):
            self.assertFalse(any(" mask " in row for row in exp.asset_trace(name)))

    def test_overflow_and_modes(self):
        moved={exp.address(pc) for pc in self.moving}
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for group,addr,n,length in (("markers",0x420001,32768,73730),
                                        ("markers43",0x430000,65536,81920),
                                        ("markers44",0x440000,65536,87040)):
                path=root/group/"routes.bin"
                path.parent.mkdir()
                data=bytearray(b"0"*length)
                for pc in moved:
                    if addr<=pc<addr+n:
                        data[pc-addr]=49
                path.write_bytes(data)
            self.assertEqual(exp.verify_markers(root,moved),242690)
            self.assertEqual(data[0x5C01:0x6001].count(b"1"),11)
            for pos in (0x5C00,data.index(49),65536,74752,83968,87039):
                changed=data.copy()
                changed[pos]^=1
                path.write_bytes(changed)
                with self.subTest(pos=pos),self.assertRaises(ValueError):
                    exp.verify_markers(root,moved)

    def test_nested_returns(self):
        self.assertEqual(exp.mapped("7861 event 852 ED 5FBF 6A92".split(),"trace",self.spans),
                         "7861 event 852 44 5FBF 6A92".split())
        self.assertEqual(exp.mapped("14211 step 853 EF74F9 761D 01 ED6A83 6A92".split(),"calls",self.spans),
                         "14211 step 853 4374F9 761D 01 446A83 6A92".split())
        for pc in (0xED5BFF,0xED8000,0xEF8800,0xE1AA00,0x7ED56E):
            self.assertEqual(exp.address(pc),pc)

    def test_timed_opening_rejects_drift(self):
        # 840 has timed tiles and no prompt-driven page dumps.
        with TemporaryDirectory() as tmp:
            old,new=Path(tmp)/"control",Path(tmp)/"passages840"
            for path,bank in ((old,"ED"),(new,"44")):
                path.mkdir()
                for name in ("calls","windows","stock","slots"):
                    (path/(name+".tsv")).write_text("")
                (path/"trace.tsv").write_text(f"813 event 840 {bank} 7046 729A\n3500 done 7\n")
                (path/"cue1770.bin").write_bytes(b"tiles")
            def compare():
                return exp.compare_scene(old,new,self.spans,self.moving)
            self.assertEqual(compare()[0]["pages"],0)
            (new/"cue1770.bin").write_bytes(b"other")
            with self.assertRaisesRegex(ValueError,"timed tiles"):
                compare()
            (new/"cue1770.bin").write_bytes(b"tiles")
            (new/"trace.tsv").write_text("814 event 840 44 7046 729A\n3500 done 7\n")
            with self.assertRaisesRegex(ValueError,"Changed trace"):
                compare()
