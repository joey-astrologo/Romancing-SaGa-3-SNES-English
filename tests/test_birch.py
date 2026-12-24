"""Integrated cartridge, panel rendering and video-transfer regressions."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import action_birch as actions, batch, birch_build, birch_expansion, birch_panels
from tools import birch_preview, brook_storage, latin, latest, regression as r, relay_build
from tools import willow_build


class Birch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=willow_build.build()
        cls.trial=birch_build.build(cls.parent)

    def test_cartridge(self):
        _,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),"256dba80616d44a6b465fab1bed3f142adfc8940486c33a375714dbcb8834a63")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["birch_parent"],brook_storage.WILLOW)
        self.assertEqual((report["passages"],report["birch"],len(events),len(markers)),(116,61003,52,1600))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=2855,largest=1536,spans=6,directory_slots=21,before_camp=959))

    def test_combined_expansion(self):
        cart,spans,markers=birch_expansion.relocate(self.trial,r.sha(self.trial[1]))
        self.assertEqual(r.sha(cart),"65661c22cb84875385634c78022c7705e8b3177410c00e8570043772f9438c78")
        self.assertEqual((len(spans),len(markers),sum(b-a for a,b in spans.values())),(32,777,16048))
        for src in (0x216000,0x2f6000):
            self.assertEqual(cart[src:src+8192],b"\xff"*8192)
        self.assertEqual(cart[0x2d5fbf:0x2d6a92],self.trial[1][0x2d5fbf:0x2d6a92])

    def test_export_and_save_isolation(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(latest,"DEST",Path(folder)):
            srm=(Path(folder)/birch_preview.ROM).with_suffix(".srm")
            srm.write_bytes(b"save")
            birch_preview.publish(self.trial)
            ips=(Path(folder)/birch_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"ace8bf2931ab6f9b81b02dbd219f202e92df06d8086eabb8b8411fa2ae199ea4")
            self.assertEqual(latest.apply(self.trial[0],ips),self.trial[1])
            self.assertEqual(srm.read_bytes(),b"save")

    def test_ordinary_source_dispatch(self):
        image=self.trial[1]
        self.assertEqual(image[0x2cc76:0x2cc7c],bytes.fromhex("86 aa 22 72 f0 ff"))
        # A previous dispatcher saved all registers and made Khalid leave
        # the forest battle early. Unrelated sources must fall through to
        # the native draw after the eight 16-bit comparisons.
        code=image[0x3ff072:0x3ff0aa]
        self.assertEqual(code[0],8)
        for i,src in enumerate((*actions.ACTIONS,0x3788,0x363e,0x380a)):
            k=1+i*5
            self.assertEqual(code[k:k+4],bytes((0xe0,src&255,src>>8,0xf0)))
            self.assertEqual(k+5+code[k+4],46 if i<5 else 51)
        self.assertEqual(code[41:],bytes.fromhex("28 5c da aa fe 28 5c 13 e0 ff 28 5c 15 9f f9"))

    def test_source_and_bank_guards(self):
        edits=actions.edits(self.parent[1])
        for pos in [0x2cc76,0x2cc85,0x399f15,*[0x3d0000+src for src in actions.ACTIONS],
                    *[a+len(data)-1 for a,data in edits[2:]]]:
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                image=bytearray(self.parent[1])
                image[pos]^=1
                actions.edits(image)

    def test_tiles_fit_and_include_right_edge(self):
        image=self.trial[1]
        for label,_,_,old,width,_,addresses in actions.ACTIONS.values():
            points,actual=latin.compose(label,batch.FONT)
            self.assertTrue(old*16<actual<=width)
            outline={(x+i,y+j) for x,y in points for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-points
            for j in (0,1):
                if len(addresses)==2:
                    a=addresses[j]
                    row=image[a:a+2*width+16]
                else:
                    a,b=addresses[2*j:2*j+2]
                    row=image[a:a+96]+image[b:b+2*width-80]
                self.assertEqual(row[-16:],bytes.fromhex("fc84")*8)
                for y in range(j*8,j*8+8):
                    for x in range(width):
                        offset=x//8*16+(y%8)*2
                        color=sum(((row[offset+i]>>(7-x%8))&1)<<i for i in (0,1))
                        self.assertEqual(color,1 if (x,y) in points else 3 if (x,y) in outline else 2*((x+y)&1))

    def test_storage(self):
        available=brook_storage.candidates(self.parent,brook_storage.WILLOW)
        self.assertEqual((len(available),sum(b-a for a,b in available)),(46,5730))
        for module in (actions,birch_build.reward_birch):
            for start,data in module.edits(self.parent[1]):
                self.assertEqual(self.trial[1][start:start+len(data)],data)
                if start>0x2ffff and start not in birch_build.reward_birch.REPLACEMENTS:
                    self.assertTrue(any(a<=start and start+len(data)<=b for a,b in available))
        for pos in (0x3ff760,0x3ddfa0,0x399e48):
            self.assertEqual(self.trial[1][pos],255)


class Uploads(unittest.TestCase):
    def test_reject_partial_early_late_and_neighbor_changes(self):
        old,new=b"a"*2048,b"b"*2048
        base=bytes(65536)
        left=base[:0x4000]+old+base[0x4800:]
        right=base[:0x4000]+new+base[0x4800:]
        birch_panels.frame_check(left,right,old,new,8718,8718)
        birch_panels.frame_check(base,base,old,new,8717,8718)
        for first,second,t in ((left,base,8718),(base,right,8717),(left,right[:0x47ff]+base[0x47ff:],8718),
                               (left,right[:0x4800]+b"x"+right[0x4801:],8718)):
            with self.assertRaises(ValueError):
                birch_panels.frame_check(first,second,old,new,t,8718)
