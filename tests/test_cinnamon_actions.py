"""Palace action gates and whole-route controller comparisons."""
import json
from unittest import TestCase,skipUnless

from tools import cinnamon_actions as q


def dispatch(rom,source,bank=0xfd,origin=0x105,width=1,actor=0x1597,head=False):
    # Enter at the Kick comparison or before the Bite branch.
    pc=0x5e6ea0 if head else 0x3a5e5f
    accumulator=bank
    stack=["flags"]
    size=1
    for _ in range(64):
        if pc in (0x5eaa28,0x5eac87,0x5e6eae,0x5ea828,0x5e6215,0xed5e7d,0xfeaada):
            return pc,tuple(stack),accumulator
        op=rom[pc]
        if op in (0xe0,0xc9):
            n=2 if op==0xe0 else size
            value=int.from_bytes(rom[pc+1:pc+1+n],"little")
            current=source if op==0xe0 else accumulator
            zero,carry=current==value,current>=value
            pc+=n+1
        elif op in (0x90,0xb0,0xf0,0xd0):
            rel=int.from_bytes(rom[pc+1:pc+2],"little",signed=True)
            pc+=2
            if {0x90:not carry,0xb0:carry,0xf0:zero,0xd0:not zero}[op]:
                pc+=rel
        elif op==0x4c:
            pc=pc&0xff0000|int.from_bytes(rom[pc+1:pc+3],"little")
        elif op==0x5c:
            pc=int.from_bytes(rom[pc+1:pc+4],"little")
        elif op==0x28 and stack.pop()=="flags":
            pc+=1
        elif op==0xc2 and rom[pc+1]==0x30:
            size=2
            pc+=2
        elif op==0x48:
            stack.append(accumulator)
            pc+=1
        elif op==0x68:
            accumulator=stack.pop()
            pc+=1
        elif op==0xa5:
            accumulator={0x7e:origin,0x80:width,0x9e:actor}[rom[pc+1]]
            pc+=2
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Reader loop")


class PalaceTitles(TestCase):
    def test_panels(self):
        self.assertEqual(len(q.strip()),352)
        self.assertEqual(q.strip(),q.a.pack("Headbutt",80,(17,18)))
        packed=q.a.pack("Impale",48,(8,9))
        narrow=q.impale_strip()
        self.assertEqual(len(narrow),224)
        for index in (0,112):
            self.assertEqual(narrow[index:index+96],packed[index+16:index+112])
            self.assertEqual(narrow[index+96:index+112],bytes.fromhex("fc84")*8)
        self.assertFalse(set(q.WINDOWS["Headbutt"])&set(q.WINDOWS["Impale"]))

    @skipUnless(q.CART.exists(),"requires local Cinnamon")
    def test_assembly(self):
        base=q.CART.read_bytes()
        head=q.apply(base,impale=False)
        both=q.apply(base)
        self.assertEqual((q.r.sha(head),q.r.sha(both)),(q.HEAD,q.SHA))
        with self.assertRaisesRegex(ValueError,"Expected Cinnamon"):
            q.apply(both)
        with self.assertRaisesRegex(ValueError,"Occupied Impale mirror"):
            q.impale_edits(both)
        with self.assertRaisesRegex(ValueError,"Changed earlier Bite"):
            q.impale_edits(head,with_scratch=True)
        self.assertEqual(base[0x3a5e5f:0x3a5e6d],both[0x3a5e5f:0x3a5e6d])
        self.assertEqual(base[0x3a5e6e:0x3a5e7e],both[0x3a5e6e:0x3a5e7e])
        self.assertEqual(base[0x5e6ea5:0x5e6f0e],both[0x5e6ea5:0x5e6f0e])
        accepted=(0x5eaa28,(),0xfd)
        impale=(0x5eac87,("flags",0xfd),1)
        for ptr in range(0x3350,0x3792):
            self.assertEqual(dispatch(both,ptr,width=5,head=True),
                             accepted if ptr==0x360c else dispatch(base,ptr,width=5,head=True))
        for ptr in range(0x2cd4,0x3350):
            self.assertEqual(dispatch(both,ptr),impale if ptr==0x3274 else dispatch(base,ptr))
        for ptr,width,ok in ((0x360c,5,accepted),(0x3274,1,impale)):
            for key,target in (("bank",0xfd),("origin",0x105),("width",width),("actor",0x1597)):
                for value in range(256 if key=="bank"else 65536):
                    fields={"width":width,key:value}
                    self.assertEqual(dispatch(both,ptr,head=width==5,**fields),
                                     ok if value==target else (0xfeaada,(),value if key=="bank"else 0xfd))

    @skipUnless(q.CART.exists()and (q.scratch.sequoia.FINAL/"test.sfc").exists(),"requires Scratch source")
    def test_scratch(self):
        source=q.CART.read_bytes()
        prior=q.scratch.parent()
        for letter,digest in q.BRIDGES.items():
            old=q.a.k.h.yew.join(source,prior,q.scratch.edits(prior,shift=letter=="B"))
            image=q.apply(old,with_scratch=True)
            self.assertEqual(q.r.sha(image),digest)
            self.assertEqual(old[0x5ea805:0x5ea874],image[0x5ea805:0x5ea874])
            for ptr in range(0x2cd4,0x3350):
                width=3 if ptr==0x3256 else 1
                self.assertEqual(dispatch(image,ptr,width=width),
                                 (0x5eac87,("flags",0xfd),1) if ptr==0x3274 else dispatch(old,ptr,width=width))

    @skipUnless((q.ROOT/"results.json").exists(),"requires private palace recordings")
    def test_recordings(self):
        report=q.verify()
        self.assertEqual(report,json.loads((q.ROOT/"results.json").read_text()))
        self.assertEqual(report["forest"],54517)
        self.assertEqual(sum(x["observations"]for x in report["camp"]),214590)
        self.assertEqual(sum(x["commands"]for x in report["camp"]),174000)
        self.assertEqual(sum(x["temporary"]for x in report["camp"]),137)
        self.assertEqual(sum(len(x["scratch"])for x in report["camp"]),5)
        self.assertEqual(report["assisted"]["Headbutt"]["master_delta"],[6,256,0])
        self.assertEqual(report["assisted"]["Impale"]["master_delta"],[0,422,0])
        for letter in q.BRIDGES:
            self.assertEqual(report["assisted"][letter]["master_delta"],[0,492,0])
        self.assertEqual(report["single"]["video"]["visible"],34)
        self.assertEqual(report["both"]["video"],dict(frames=6684,visible=68,transfers=71,titles={
            "Headbutt":dict(margins=[17,18],ink=255,outline=226),
            "Impale":dict(margins=[8,9],ink=183,outline=165)}))
