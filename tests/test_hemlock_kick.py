"""Dispatch boundaries, local Steam evidence and paired Kick regressions."""
from unittest import TestCase,skipUnless
from tools import hemlock_kick as k

REDWOOD=k.r.WORK/"redwood/trial"


def select(image,source,actor=0x1597,origin=0x105,width=3,bank=0xfd):
    """Follow the assembled path with the flags from the 34CC comparison."""
    pc=0x5e6c80
    zero=source==0x34cc
    carry=True
    size=1
    stack=["P"]
    accumulator=bank
    for _ in range(45):
        if pc in (0xed5e7d,0x5e6cc5,0x5e6ec8,0xfeaada):
            return pc,stack,accumulator
        op=image[pc]
        if op in (0xe0,0xc9):
            n=2 if op==0xe0 else size
            value=int.from_bytes(image[pc+1:pc+1+n],"little")
            current=source if op==0xe0 else accumulator
            zero,carry=current==value,current>=value
            pc+=1+n
        elif op in (0x80,0xb0,0xd0,0xf0):
            step=int.from_bytes(image[pc+1:pc+2],"little",signed=True)
            pc+=2
            if {0x80:True,0xb0:carry,0xd0:not zero,0xf0:zero}[op]:
                pc+=step
        elif op==0xa5:
            accumulator={0x9e:actor,0xac:bank,0x7e:origin,0x80:width}[image[pc+1]]
            zero=accumulator==0
            pc+=2
        elif op==0x5c:
            pc=int.from_bytes(image[pc+1:pc+4],"little")
        elif op==0x4c:
            pc=pc&0xff0000|int.from_bytes(image[pc+1:pc+3],"little")
        elif op==0xc2 and image[pc+1]==0x30:
            size=2
            pc+=2
        elif op==0xea:
            pc+=1
        elif op==0x48:
            stack.append(accumulator)
            pc+=1
        elif op==0x68:
            accumulator=stack.pop()
            pc+=1
        elif op==0x28 and stack.pop()=="P":
            pc+=1
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in panel branch")


class Kick(TestCase):
    def test_margins(self):
        self.assertEqual(len(k.strip()),224)
        for name,(ptr,record),gaps in zip(("Kick","Peck","Crossbolt","Caldawing"),k.RECORDS.items(),
                                        ((14,14),(20,21),(36,36),(31,32))):
            self.assertEqual(record[3],name)
            left,right,_=k.EDGES[ptr]
            self.assertEqual(k.b.layout(name,right-left-1)[0],gaps)

    @skipUnless(k.CART.exists(),"requires private Hemlock")
    def test_dispatch(self):
        parent=k.CART.read_bytes()
        trial=k.apply(parent)
        self.assertEqual(k.r.sha(parent),k.BASE)
        self.assertEqual(k.r.sha(trial),k.SHA)
        with self.assertRaisesRegex(ValueError,"staged Hemlock"):
            k.apply(trial)
        with self.assertRaisesRegex(ValueError,"Unrelated change"):
            k.pair_images(parent,parent)
        with self.assertRaisesRegex(ValueError,"Changed action hook"):
            k.pair_images(trial,trial)
        fallback=0xfeaada
        kick=0x5e6ec8
        sylvan=0x5e6cc5
        for source in range(0x34cc,0x3616):
            for actor,width in ((0x1597,3),(0x15a6,6),(0x15b5,6)):
                expected=(0xed5e7d if source==0x34cc else
                          kick if source==0x35b2 and width==3 else
                          sylvan if source==0x358a and width==6 else fallback)
                self.assertEqual(select(trial,source,actor,width=width),(expected,["P"]if source==0x34cc else [],0xfd))
        for actor in range(65536):
            self.assertEqual(select(trial,0x35b2,actor),(kick if actor==0x1597 else fallback,[],0xfd))
            self.assertEqual(select(trial,0x358a,actor,width=6),(sylvan if actor in (0x15a6,0x15b5) else fallback,[],0xfd))
        for source,actor,width,hit in ((0x35b2,0x1597,3,kick),(0x358a,0x15b5,6,sylvan)):
            for x in range(256):
                self.assertEqual(select(trial,source,actor,width=width,bank=x),(hit if x==0xfd else fallback,[],x))
                self.assertEqual(select(trial,source,actor,width=x),(hit if x==width else fallback,[],0xfd))
            for x in (0,5,0x104,0x106,0x1504,0xffff):
                self.assertEqual(select(trial,source,actor,x,width),(fallback,[],0xfd))

    @skipUnless((k.ROOT/"results.json").exists(),"requires paired recordings")
    def test_paired(self):
        result=k.verify()
        self.assertEqual(result,k.json.loads((k.ROOT/"results.json").read_text()))
        self.assertEqual(result["kick"],dict(ink=127,outline=125,margins=[14,14]))
        self.assertEqual(result["mesen"]["clock_delta"],[0,0,0])
        self.assertEqual(sum(x["frames"]for x in result["camp"]),214590)
        self.assertEqual(sum(x["battle"]for x in result["camp"]),174000)
        self.assertEqual([len(x["kicks"])for x in result["camp"]],[5,2,1,2,2,4])
        self.assertEqual((result["forest"],result["snapshots"]),(54517,40))
        self.assertEqual([x["slot"]for x in result["inventory"]],[101,40,21,223])

    @skipUnless((REDWOOD/"kick/results.json").exists(),"requires private joined recordings")
    def test_redwood(self):
        pair=[(REDWOOD/f).read_bytes()for f in ("no-kick.sfc","test.sfc")]
        self.assertEqual([k.r.sha(im)for im in pair],
                         ["3d015c7e2d4fc70e64f59f52dcf6069223342704e0dd1ebdcc6bd7d47f74684c",
                          "dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6"])
        result=k.verify(REDWOOD/"kick",*pair)
        self.assertEqual(result,k.json.loads((REDWOOD/"kick/results.json").read_text()))
        self.assertEqual((result["forest"],result["snapshots"]),(54517,40))
        self.assertEqual(result["kick"]["margins"],[14,14])
        self.assertEqual(result["mesen"]["frames"],2800)
