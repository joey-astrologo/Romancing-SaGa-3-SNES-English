"""Integrated cartridge, forest action boundaries and the experimental relocation."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import action_linden, action_willow, aspen_build, batch, brook_storage, latest
from tools import linden_build, linden_cases, linden_expansion, linden_preview, regression as r, storage


class Linden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=aspen_build.build()
        cls.trial=linden_build.build(cls.parent)

    def test_cartridge(self):
        _,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),linden_expansion.LAYOUT.parent)
        self.assertEqual(len(image),0x400000)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual((report["passages"],len(events),len(markers)),(117,52,1615))
        self.assertEqual(sum(size for _,size in report["script_gaps"]),2783)
        with self.assertRaisesRegex(ValueError,"Expected Aspen"):
            linden_build.build(self.trial)

    def test_patch_and_save(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(latest,"DEST",Path(folder)):
            save=(Path(folder)/linden_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"keep")
            linden_preview.publish(self.trial)
            data=(Path(folder)/linden_preview.IPS).read_bytes()
            self.assertEqual(r.sha(data),"87eee474b29eafc00ceea22d9ec1c8bae97cc0cc56e78fe8aaa1aafb787e5a0d")
            self.assertEqual(latest.apply(self.trial[0],data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"keep")

    def test_sources_and_free_space(self):
        for pos in (0x2cc78,0x2cc85,0x3ff072,0x3fe0cb,0x2f2f40,0x2f487f,0x3d2cd4,
                    0x3d2860,0x3d34cc,0x3d3260,0x2e6580,0x2271d0,0x237784):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                data=bytearray(self.parent[1])
                data[pos]^=1
                action_linden.edits(data)

    def test_reserved_data(self):
        for start,end in storage.BATTLE_TABLES:
            self.assertEqual(self.trial[1][start:end],self.trial[0][start:end])
        for pos in (0x3ff760,0x3ddfa0,0x23ffc0):
            image=bytearray(self.trial[1])
            image[pos]=0
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,"startup"):
                brook_storage.verify(Path("."),self.parent,(None,image,self.trial[2]),brook_storage.ASPEN)

    def test_four_rows(self):
        original=bytes(i//16 for i in range(2048))
        for src,(label,_,_,old,new,_,locations) in action_linden.ACTIONS.items():
            panel=linden_cases.panel(original,src)
            self.assertEqual(len(panel),len(original))
            self.assertLessEqual(batch.width(label),16*new)
            for i in range(4):
                x=i*512+64
                end=x+new*32
                edge=x+max(old*32,48)
                self.assertEqual(panel[x-64:x],original[x-64:x])
                self.assertEqual(panel[end:end+16],original[edge:edge+16])
                self.assertEqual(panel[end+16:x+448],original[end+16:x+448])
                if i in (1,2):
                    ink=action_willow.strips(label,new)[i-1]
                    self.assertEqual(panel[x:x+len(ink)],ink)
                    if new==old:
                        self.assertEqual(panel[x+len(ink):end],original[x+len(ink):end])
                    elif label=="Bite":
                        self.assertEqual(panel[edge:end],original[edge-16:edge])
                        ink+=bytes.fromhex("005500aa")*4
                    # Wider frames include the right edge tile in the transfer.
                    upload=ink+(bytes.fromhex("fc84")*8 if new>old else b"")
                    half=len(locations)//2
                    places=locations[(i-1)*half:i*half]
                    size=64 if half>1 else len(upload)
                    chunks=[upload[k:k+size] for k in range(0,len(upload),size)]
                    self.assertEqual(len(chunks),len(places))
                    for address,chunk in zip(places,chunks):
                        self.assertEqual(self.trial[1][address:address+len(chunk)],chunk)
                else:
                    self.assertEqual(panel[edge:end],original[edge-16:edge]*((end-edge)//16))

    def test_anchors_and_frame_timing(self):
        sources=(0x34cc,0x3260,0x2cd4)
        rows=[]
        for source in sources:
            _,_,slot,width,_,actor,_=action_linden.ACTIONS[source]
            for hook in ("C2CC78","C2CC7C","C2CCA4"):
                rows.append(f"100 {hook} FD{source:04X} 0105 {width:04X} {actor:04X} {slot:02X} 0000 200".split())
        rows[-1][-2]="FF58"
        after=[line.copy() for line in rows]
        after[-1][-2]="FF78"
        after[-1][-1]="327"
        self.assertEqual(linden_cases.timing(rows,after,sources)[-1],127)
        for i,column,value in ((0,-1,"201"),(1,-1,"456"),(2,0,"101"),(4,5,"15A6"),
                               (8,-2,"FF58"),(8,-1,"328")):
            damaged=[line.copy() for line in after]
            damaged[i][column]=value
            with self.subTest(row=i,column=column),self.assertRaises(ValueError):
                linden_cases.timing(rows,damaged,sources)

    def test_experimental_layout(self):
        cart,spans,moved=linden_expansion.relocate(self.trial)
        self.assertEqual(r.sha(cart),"1f5f36964dc74674996973a9067de65f8aa796bee039b2c5583c8ef6f1859a93")
        self.assertEqual((len(spans),sum(b-a for a,b in spans.values()),len(moved)),(47,24364,1551))
        self.assertEqual(cart[0x437414:0x437665],self.trial[1][0x2f7414:0x2f7665])
        settings=linden_expansion.exp.asset_addresses(self.trial,linden_expansion.LAYOUT)
        self.assertTrue(settings["RS_CAPTURE"].endswith("camp_aspen.lua"))
        self.assertEqual((settings["RS_ESCORT"],settings["RS_REQUEST"]),("4464FF","4468D3"))
        self.assertEqual(cart[0x450004],0x43)
        self.assertEqual(cart[0x450100:0x4501c0],self.trial[1][0x2dcf40:0x2dd000])
        with self.assertRaisesRegex(ValueError,"EF overflow"):
            linden_expansion.relocate((*self.trial[:5],set(self.trial[5])|{0xef8801}))
        with self.assertRaisesRegex(ValueError,"marker manifest"):
            linden_expansion.relocate((*self.trial[:5],set(self.trial[5])-{min(self.trial[5])}))
