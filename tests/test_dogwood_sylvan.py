"""Check both Sylvan dispatch revisions, the two actors and the rejected wait."""
from unittest import TestCase,skipUnless
from tools import dogwood_sylvan as s


def dispatch(image,source,actor,origin=0x105,width=6,bank=0xfd):
    """Follow the changed 65816 branches up to the native call or the wait."""
    pc=0x3a5e5a
    accumulator=None
    stack=1
    zero=carry=None
    for _ in range(40):
        if pc in (0x3a5e5f,0x5e6cc5,0xed5e7d,0xfeaada):
            return pc,stack
        op=image[pc]
        if op in (0xe0,0xc9,0x29):
            value=int.from_bytes(image[pc+1:pc+3],"little")
            if op==0x29:
                accumulator&=value
            else:
                current=source if op==0xe0 else accumulator
                zero,carry=current==value,current>=value
            pc+=3
        elif op in (0x80,0xb0,0xd0,0xf0):
            step=int.from_bytes(image[pc+1:pc+2],"little",signed=True)
            pc+=2
            if {0x80:True,0xb0:carry,0xd0:not zero,0xf0:zero}[op]:
                pc+=step
        elif op==0xa5:
            accumulator={0x9e:actor,0xac:bank,0x7e:origin,0x80:width}[image[pc+1]]
            pc+=2
        elif op==0x5c:
            pc=int.from_bytes(image[pc+1:pc+4],"little")
        elif op==0xc2:
            pc+=2
        elif op in (0x48,0x68,0x28,0xea):
            stack+={0x48:1,0x68:-1,0x28:-1,0xea:0}[op]
            pc+=1
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in action dispatch")


class Sylvan(TestCase):
    def test_art_and_cases(self):
        self.assertEqual(len(s.strip()),384)
        self.assertEqual(s.b.layout(s.NAME,88)[0],(14,15))
        self.assertEqual(sum(map(len,s.CASES.values())),18)
        self.assertEqual(set(s.CASES),set(range(8)))
        self.assertEqual(sum(1 for seq in s.CASES.values()for _,who,_,_ in seq if who=="15b5"),7)
        for key in s.CASES:
            self.assertEqual(len(s.frames(key)),len(set(s.frames(key).values())))

    @skipUnless((s.ROOT/"control/test.sfc").exists(),"requires Faye trial")
    def test_selection_and_wait(self):
        base=(s.ROOT/"control/test.sfc").read_bytes()
        prior,trial=s.apply(base),s.balanced(base)
        self.assertEqual((s.r.sha(prior),s.r.sha(trial)),(s.SHA,s.EARLY))
        self.assertEqual(prior[:0x5e6cc5],trial[:0x5e6cc5])
        self.assertEqual(prior[0x5e6cfd:],trial[0x5e6cfd:])
        self.assertEqual(prior[0x5e6cf5:0x5e6cfd],trial[0x5e6cc5:0x5e6ccd])
        self.assertEqual(prior[0x5e6cc5:0x5e6cf5],trial[0x5e6ccd:0x5e6cfd])
        with self.assertRaisesRegex(ValueError,"Wrong Sylvan Dart parent"):
            s.apply(trial)
        draw=(0x5e6cc5,0)
        native=(0xfeaada,0)
        for source in range(0x3616):
            expected=(0x3a5e5f,1)if source<0x34cc else (0xed5e7d,1)if source==0x34cc else (
                draw if source==0x358a else native)
            self.assertEqual(dispatch(trial,source,0x15a6),expected)
        for actor in range(65536):
            self.assertEqual(dispatch(trial,0x358a,actor),draw if actor in (0x15a6,0x15b5)else native)
        for actor in (0x15a6,0x15b5):
            self.assertEqual(dispatch(trial,0x358a,actor,origin=0x107),native)
            for x in range(256):
                self.assertEqual(dispatch(trial,0x358a,actor,width=x),draw if x==6 else native)
                self.assertEqual(dispatch(trial,0x358a,actor,bank=x),draw if x==0xfd else native)

    @skipUnless((s.ROOT/"results.json").exists(),"requires private Sylvan pair")
    def test_both_timings(self):
        for early in (True,False):
            data=s.verify(early=early)
            self.assertEqual((data["frames"],data["snapshots"],data["actions"]),(54517,40 if early else 35,18))
            self.assertEqual(data["mesen"],dict(samples=2800,sylvan=-2 if early else 4,feint=0,native=0))
            self.assertEqual(data["monika"],dict(frames=35900,shots=37))
            for row in data["rows"]:
                for scene in row["scenes"]:
                    self.assertEqual((scene["ink"],scene["outline"],scene["margins"]),(305,284,[14,15]))

    @skipUnless((s.ROOT/"sixth/6/party.z").exists(),"requires the insufficient wait")
    def test_rejected_delay(self):
        old,new=[s.ROOT/k/"6"for k in ("control","sixth")]
        self.assertEqual(s.r.sha((new/"test.sfc").read_bytes()),s.NEGATIVE)
        a,c=[s.zlib.decompress((d/"party.z").read_bytes())for d in (old,new)]
        width=s.forest.STRIDE
        changes=[i//width+s.forest.FIRST for i in range(0,len(a),width)if a[i:i+width]!=c[i:i+width]]
        self.assertEqual(changes[:2],[13515,13652])
        delta=(13515-s.forest.FIRST)*width
        self.assertEqual([j for j,(x,y)in enumerate(zip(a[delta:delta+width],c[delta:delta+width]))if x!=y],
                         [0x5a2,0x5a3])
