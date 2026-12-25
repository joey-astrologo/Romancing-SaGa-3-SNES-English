"""Exercise the complete modified range of the Scratch comparison."""
import json
from unittest import TestCase,skipUnless

from tools import sequoia_actions as q


def dispatch(rom,source,bank=0xfd,origin=0x105,width=3,actor=0x1597):
    # Earlier checks select Bite and the outer ranges before this point.
    pc=0x3a5e69
    accumulator=bank
    stack=["flags"]
    size=1
    for _ in range(64):
        if pc in (0x5ea828,0x5e6215,0xed5e7d,0xfeaada):
            return pc,tuple(stack),accumulator
        op=rom[pc]
        if op in (0xe0,0xc9):
            n=2 if op==0xe0 else size
            value=int.from_bytes(rom[pc+1:pc+1+n],"little")
            current=source if op==0xe0 else accumulator
            zero,carry=current==value,current>=value
            pc+=n+1
        elif op in (0xb0,0xf0,0xd0):
            rel=int.from_bytes(rom[pc+1:pc+2],"little",signed=True)
            pc+=2
            if {0xb0:carry,0xf0:zero,0xd0:not zero}[op]:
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


class Scratch(TestCase):
    def test_left_and_center(self):
        old,new=q.strip(),q.strip(True)
        self.assertEqual(len(old),224)
        self.assertNotEqual(old,new)
        for i in (0,112):
            self.assertEqual(old[i:i+16],new[i:i+16])
            for n in range(16):
                positions=range(i+16+n,i+112,16)
                x,y=[int.from_bytes(bytes(buf[j]for j in positions),"big")for buf in (old,new)]
                self.assertEqual(y,(x>>2)|((x&3)<<46))

    @skipUnless(q.bird.CART.exists()and (q.sequoia.FINAL/"test.sfc").exists(),"requires local cartridges")
    def test_assembly(self):
        base=q.parent()
        left,right=q.apply(base),q.apply(base,shift=True)
        self.assertEqual([q.r.sha(v)for v in (left,right)],[q.SHA,q.CENTER])
        self.assertEqual(left[0x5ea800:0x5ea900],right[0x5ea800:0x5ea900])
        with self.assertRaisesRegex(ValueError,"Unexpected Scratch overlay"):
            q.pair_images(base,right)
        with self.assertRaisesRegex(ValueError,"Expected Sequoia"):
            q.apply(left)
        accepted=(0x5ea828,(),0xfd)
        for ptr in range(0x2cd4,0x3350):
            if ptr==0x3260:
                continue
            self.assertEqual(dispatch(left,ptr),accepted if ptr==0x3256 else dispatch(base,ptr))
        for key,target in (("bank",0xfd),("origin",0x105),("width",3),("actor",0x1597)):
            for val in range(256 if key=="bank"else 65536):
                self.assertEqual(dispatch(left,0x3256,**{key:val}),
                    accepted if val==target else (0xfeaada,(),val if key=="bank"else 0xfd))

    @skipUnless((q.ROOT/"results.json").exists(),"requires private Scratch runs")
    def test_both(self):
        reports=[q.verify(shift=shift)for shift in (False,True)]
        self.assertEqual(reports,json.loads((q.ROOT/"results.json").read_text()))
        self.assertEqual(reports[0]["routes"],reports[1]["routes"])
        for report,margins in zip(reports,([3,7],[5,5])):
            self.assertEqual(report["panel"],dict(name="Scratch",margins=margins,ink=198,outline=203))
            self.assertEqual(report["assisted"],dict(frames=2800,return_delta=[-48,388,0],next_delta=[-8,388,0]))
            routes=report["routes"]
            self.assertEqual(sum(x["observations"]for x in routes),214590)
            self.assertEqual(sum(x["commands"]for x in routes),174000)
            self.assertEqual(sum(len(x["actions"])for x in routes),5)
            self.assertEqual(sum(x["temporary"]for x in routes),137)
