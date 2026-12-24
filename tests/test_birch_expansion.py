"""Direct selector and marker dispatch for the second relocated pool."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import birch_expansion as b, willow_build


class BirchExpansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=willow_build.build()
        cls.source=cls.parent[2]["sha256"]
        cls.cart,cls.spans,cls.moving=b.relocate(cls.parent,cls.source)

    def test_layout_and_checksums(self):
        cart=self.cart
        self.assertEqual(b.r.sha(self.parent[1]),self.source)
        self.assertEqual(b.r.sha(cart),"a74cc0dadd35b7d1f66a0f6fc955dbffb6d86f944facb02205bc87a7155c2415")
        self.assertEqual(len(cart),0x800000)
        self.assertEqual((len(self.spans),len(self.moving),sum(y-x for x,y in self.spans.values())),
                         (32,777,16048))
        for start,stop,target in ((0x216000,0x217F65,0x426000),(0x2F6000,0x2F7F4B,0x436000)):
            self.assertEqual(cart[start:start+8192],b"\xff"*8192)
            self.assertEqual(cart[target:target+stop-start],self.parent[1][start:stop])
            # The remaining bytes at either destination still mirror the original cartridge.
            self.assertEqual(cart[target+stop-start:target+8192],
                             self.parent[1][target+stop-start-0x400000:target+8192-0x400000])
        total=sum(cart)&65535
        for pos in (0xFFDC,0x40FFDC):
            self.assertEqual(struct.unpack_from("<HH",cart,pos),(total^65535,total))

    def test_all_direct_slots(self):
        rows={n:(a,c) for n,a,c in self.parent[4]}
        for n in range(3072):
            a,c=rows.get(n,(0,0))
            bank=0xC0+(a>>16) if n in rows else 0
            if n in b.maple_expansion.EVENTS:
                bank=0x42
            if n in b.EVENTS:
                bank=0x43
            self.assertEqual(struct.unpack_from("<HBH",self.cart,0x410000+5*n),
                             (a&65535,bank,c&65535))
        self.assertEqual(self.cart[0x2DFE0A:0x2DFE0E],bytes.fromhex("c9 43 f0 12"))
        self.assertEqual(self.cart[0x2DF800:0x2DFC00],self.parent[1][0x2DF800:0x2DFC00])
        self.assertEqual(set(b.LIMITS)-dict(b.mc.routes(self.parent[2])).keys(),set())
        self.assertEqual((len(b.LIMITS),sum(n for _,n in b.LIMITS.values())),(32,339))

    def test_reject_parent_drift_and_occupied_ranges(self):
        with self.assertRaises(ValueError):
            b.relocate(self.parent,"wrong parent")
        expanded,spans,moving=b.willow_expansion.relocate(self.parent,self.source)
        for pos in (0x2DFE0B,0x2DF800,0x2F6000,0x2F7FFF,0x436000,0x215B40,0x410000+5*0x637+2):
            broken=bytearray(expanded)
            broken[pos]^=1
            with self.subTest(position=hex(pos)),self.assertRaises(ValueError), \
                    patch.object(b.willow_expansion,"relocate",return_value=(broken,spans.copy(),moving.copy())):
                b.relocate(self.parent,self.source)

    def test_marker_sweeps_and_negative_controls(self):
        moved={b.address(p) for p in self.moving}
        self.assertEqual(sum(0x436000<p<=0x438000 for p in moved),347)
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            probes=[]
            for name,start,size,count in (("markers",0x420001,32768,73730),
                                          ("markers43",0x430000,65536,81920)):
                path=root/name/"routes.bin"
                path.parent.mkdir()
                data=bytearray(b"0"*count)
                for p in moved:
                    if start<=p<start+size:
                        data[p-start]=49
                path.write_bytes(data)
                probes.append((path,data))
            self.assertEqual(b.verify_markers(root,moved),155650)
            for path,data in probes:
                for offset in (0,data.index(49),len(data)-1):
                    with self.subTest(file=path.parent.name,offset=offset),self.assertRaises(ValueError):
                        faulty=data.copy()
                        faulty[offset]^=1
                        path.write_bytes(faulty)
                        b.verify_markers(root,moved)
                    path.write_bytes(data)

    def test_address_mapping(self):
        self.assertEqual(b.address(0xEF761D),0x43761D)
        self.assertEqual(b.address(0xE16CEE),0x426CEE)
        for pc in (0xE1AA00,0xEF5FFF,0xEF8000,0xED6000,0x7E761D,0xFC6CEE):
            self.assertEqual(b.address(pc),pc)

    def test_nested_return_and_frame_mismatch(self):
        with TemporaryDirectory() as tmp:
            old,new=(Path(tmp)/role/"follow54E" for role in ("control","trial"))
            for path,bank in ((old,"EF"),(new,"43")):
                path.mkdir(parents=True)
                (path/"trace.tsv").write_text(f"7861 event 54E {bank} 65CB 6AB2\n13494 done 7\n")
                (path/"calls.tsv").write_text(f"7863 pop 54D FB7030 7057 01 {bank}65CD 6AB2\n")
                for name in ("windows.tsv","slots.tsv","stock.tsv"):
                    (path/name).write_text("")
                for n in range(29):
                    (path/f"page{n}.bin").write_bytes(bytes([n]))
            self.assertEqual(b.compare_scene(old,new,self.spans,self.moving)[0]["calls"],1)
            for tick,pc in ((7863,"EF65CD"),(7863,"4365CE"),(7864,"4365CD")):
                (new/"calls.tsv").write_text(f"{tick} pop 54D FB7030 7057 01 {pc} 6AB2\n")
                with self.subTest(tick=tick,pc=pc),self.assertRaisesRegex(ValueError,"calls"):
                    b.compare_scene(old,new,self.spans,self.moving)
