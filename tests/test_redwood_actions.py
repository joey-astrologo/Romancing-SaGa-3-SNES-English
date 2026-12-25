"""Guard every dispatch source and both matched and rejected actor positions."""
from unittest import TestCase,skipUnless
import json

from tools import redwood_actions as a


def dispatch(rom,source,actor,origin,width,bank=0xfd):
    """Follow the reader through new code to a prior entry or the wait."""
    pc=0x3a5e20
    carry=zero=None
    stack=[]
    size=1
    acc=bank
    stops=(0xed5e7d,0xfeaada,0x5e62d0,0x5e6c90,0x5e6b8f,0x5ea028,0x5ea128,0xffe013,0xf99f15)
    for _ in range(60):
        if pc in stops:
            return pc,tuple(stack),acc
        op=rom[pc]
        if op in (0xe0,0xc9):
            n=2 if op==0xe0 else size
            value=int.from_bytes(rom[pc+1:pc+1+n],"little")
            value0=source if op==0xe0 else acc
            zero,carry=value0==value,value0>=value
            pc+=1+n
        elif op in (0xf0,0xd0,0xb0,0x90):
            step=int.from_bytes(rom[pc+1:pc+2],"little",signed=True)
            pc+=2
            if {0xf0:zero,0xd0:not zero,0xb0:carry,0x90:not carry}[op]:
                pc+=step
        elif op==0x08:
            stack.append("P")
            pc+=1
        elif op==0x28 and stack.pop()=="P":
            pc+=1
        elif op==0x5c:
            pc=int.from_bytes(rom[pc+1:pc+4],"little")
        elif op==0x4c:
            pc=(pc&0xff0000)|int.from_bytes(rom[pc+1:pc+3],"little")
        elif op==0xea:
            pc+=1
        elif op==0xc2 and rom[pc+1]==0x30:
            pc+=2
            size=2
        elif op==0x48:
            stack.append(acc)
            pc+=1
        elif op==0x68:
            acc=stack.pop()
            pc+=1
        elif op==0xa5:
            acc={0x7e:origin,0x80:width,0x9e:actor}[rom[pc+1]]
            pc+=2
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in panel reader")


class Actions(TestCase):
    def test_layout(self):
        self.assertEqual(len(a.strip(0x3350)),288)
        self.assertEqual(len(a.strip(0x3c92)),512)
        self.assertEqual(a.MARGINS,{0x3350:(20,21),0x3c92:(36,36)})

    @skipUnless(a.CART.exists(),"requires Redwood")
    def test_source_and_actor_guards(self):
        parent=a.CART.read_bytes()
        image=a.apply(parent)
        self.assertEqual(a.r.sha(image),a.SHA)
        with self.assertRaisesRegex(ValueError,"Expected Redwood"):
            a.apply(image)
        with self.assertRaisesRegex(ValueError,"Unrelated trial"):
            a.pair_images(parent,parent)
        for source in range(65536):
            # A different actor must go to exactly the previous destination,
            # with the same saved status and accumulator.
            self.assertEqual(dispatch(parent,source,0x156a,0x105,4),
                             dispatch(image,source,0x156a,0x105,4))
        native=(0xfeaada,(),0xfd)
        for ptr,pc in ((0x3350,0x5ea028),(0x3c92,0x5ea128)):
            _,actor,width,*_=a.META[ptr]
            wanted=(pc,(),0xfd)
            for who in range(65536):
                self.assertEqual(dispatch(image,ptr,who,0x105,width),wanted if who==actor else native)
            for value in range(256):
                self.assertEqual(dispatch(image,ptr,actor,0x105,width,value),
                                 wanted if value==0xfd else (0xfeaada,(),value))
                self.assertEqual(dispatch(image,ptr,actor,0x105,value),wanted if value==width else native)
            for origin in (0x104,0x106,0x1504,0xffff,0):
                self.assertEqual(dispatch(image,ptr,actor,origin,width),native)

    @skipUnless((a.ROOT/"results.json").exists(),"requires private action comparisons")
    def test_pairs(self):
        report=a.verify()
        self.assertEqual(report,json.loads((a.ROOT/"results.json").read_text()))
        self.assertEqual(report["matched"]["master_delta"],[4,0,-10])
        self.assertEqual(report["rejected"]["master_delta"],[384,0,388])
        self.assertEqual(sum(x["temporary"]for x in report["routes"]),227)
        self.assertEqual(sum(x["observations"]for x in report["routes"]),214590)
        self.assertEqual(sum(x["commands"]for x in report["routes"]),174000)
        self.assertEqual(sum(len(x["actions"])for x in report["routes"]),7)
        self.assertEqual(report["khalid"]["actions"],[14861,18113,19271])
        self.assertEqual(report["forest"],54517)
        self.assertEqual(report["panels"],[dict(name="Peck",ink=128,outline=128,margins=[20,21]),
                                         dict(name="Crossbolt",ink=241,outline=247,margins=[36,36])])


class Canopy(TestCase):
    @skipUnless((a.ROOT/"light/shift/trial/reject/defend/sha256.txt").exists(),"requires private light study")
    def test_timing(self):
        images=[(a.r.WORK/"sequoia/first/battle"/label/"test.sfc").read_bytes()for label in ("control","trial")]
        self.assertEqual(a.verify_light(a.ROOT/"light",*images),dict(samples=27,phases=8,runs=8))

    def test_fixed_hashes(self):
        from unittest.mock import patch
        from pathlib import Path
        dirs=[Path("a"),Path("b")]
        with patch.object(a.r,"sha",lambda b:b),patch.object(Path,"read_bytes",return_value=a.LIGHT[13199]):
            with self.assertRaisesRegex(ValueError,"Unverified moving light"):
                a.light_shots(dirs)
        # A valid earlier phase of the first shot must also be rejected as the last shot.
        with patch.object(a.r,"sha",lambda b:b),patch.object(Path,"read_bytes",return_value=a.LIGHT[10591]):
            with self.assertRaisesRegex(ValueError,"Unverified moving light"):
                a.light_shots(dirs)
