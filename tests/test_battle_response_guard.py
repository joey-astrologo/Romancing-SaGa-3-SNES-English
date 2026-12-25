"""Guarded Chestnut dispatch. Evaluate actual branch bytes for every X value."""
from unittest import TestCase,skipUnless
from tools import battle_response as b

ROOT=b.r.WORK/"chestnut-spells/low4"
EARLY=b.r.WORK/"chestnut/joined/palace/test-early"
STREET=EARLY.parent/"street"


def dispatch(image,x):
    pc=0x3a5e20
    cycles=depth=0
    carry=zero=None
    for _ in range(48):
        if pc==0x5e6215:
            return pc,depth,cycles
        op=image[pc]
        pc+=1
        if op==0x08:
            depth+=1
            cycles+=3
        elif op==0x28:
            depth-=1
            cycles+=4
        elif op==0xe0:
            value=image[pc]+256*image[pc+1]
            pc+=2
            zero,carry=x==value,x>=value
            cycles+=3
        elif op in (0xf0,0xd0,0x90,0xb0):
            branch={0xf0:zero,0xd0:not zero,0x90:not carry,0xb0:carry}[op]
            distance=image[pc]
            pc+=1
            if branch:
                pc+=distance if distance<128 else distance-256
            cycles+=2+int(branch)
        elif op==0x5c:
            dest=int.from_bytes(image[pc:pc+3],"little")
            cycles+=4
            if dest>>16!=0x5e:
                return dest,depth,cycles
            pc=dest
        elif op==0x4c:
            pc=pc&0xff0000 | image[pc] | image[pc+1]<<8
            cycles+=3
        else:
            raise AssertionError((hex(pc-1),hex(op),hex(x)))
    raise AssertionError("Dispatch loop")


class Guard(TestCase):
    @skipUnless((ROOT/"trial/test.sfc").exists(),"requires guarded Chestnut trial")
    def test_dispatch(self):
        base=(ROOT/"control/test.sfc").read_bytes()
        fixed=(ROOT/"trial/test.sfc").read_bytes()
        self.assertEqual(b.r.sha(base),b.RESTORED)
        self.assertEqual(b.r.sha(fixed),b.GUARDED)
        self.assertEqual(b.guarded(base),fixed)
        self.assertEqual(b.r.sha(b.join(base)),"f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5")
        for x in range(65536):
            native=dispatch(base,x)
            result=dispatch(fixed,x)
            if x in b.META:
                self.assertEqual(native[:2],(0xfeaada,0))
                self.assertEqual(result[:2],(0x5e6215,1))
            else:
                self.assertEqual(result[:2],native[:2],hex(x))
                if x<0x3792 and x!=0x2860 and not 0x2cd4<=x<=0x2cde:
                    self.assertEqual(result,native,hex(x))

    @skipUnless((ROOT/"control/test.sfc").exists(),"requires Chestnut")
    def test_storage_guards(self):
        base=bytearray((ROOT/"control/test.sfc").read_bytes())
        for addr in (0x3a5e15,0x3a5e16,0x3a5e1f,0x3a5e75,0x2d5e7d,0x5e62c1):
            with self.subTest(addr=addr):
                base[addr]^=1
                with self.assertRaises(ValueError):
                    b.guarded(bytes(base))
                base[addr]^=1

    @skipUnless((ROOT/"results.json").exists(),"requires private Mesen panel captures")
    def test_turn(self):
        v=b.verify(ROOT,parent=b.RESTORED,candidate=b.GUARDED,split=True)
        self.assertEqual([q["margins"]for q in v["rows"]],[[3,5],[27,28],[9,9]])
        self.assertEqual([q["visible"]for q in v["rows"]],[[10688,10722],[10855,10889],[11328,11362]])
        self.assertEqual([q["clocks"]for q in v["rows"]],[31886,25140,19994])
        self.assertEqual(v["timing"],dict(video_samples=141,writes=270,changed=32,max_shift=32))
        self.assertEqual(b.shortcut_checks(ROOT)["total"],dict(calls=49,frames=9460,video=784))

    @skipUnless((STREET/"low4-rest/field.tsv").exists(),"requires local Snes9x route traces")
    def test_divergent_candidate_and_corrected_path(self):
        def read(folder,name):
            return (folder/name).read_bytes()
        for route,sha in (("journal",b.RESTORED),("low4",b.GUARDED),
                          ("full","f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5")):
            self.assertEqual(b.r.sha(read(EARLY/route,"test.sfc")),sha)
        control=read(EARLY/"journal","trace.tsv")
        broken=read(EARLY/"full","trace.tsv")
        self.assertEqual(len(control.splitlines()),12400)
        self.assertEqual(read(EARLY/"low4","trace.tsv"),control)
        left,right=next((a,b)for a,b in zip(control.splitlines(),broken.splitlines())if a!=b)
        self.assertEqual((left.split()[0],left.split()[3],right.split()[3]),(b"14863",b"62",b"61"))
        for i in (53371,53372,54582,54583):
            name=f"{i}.ram"
            self.assertEqual(len(read(STREET/"old",name)),131072)
            self.assertEqual(read(STREET/"low4",name),read(STREET/"old",name))
        proof=read(STREET/"low4-rest","field.tsv")
        self.assertEqual(len(proof.splitlines()),24851)
        self.assertEqual(proof,read(STREET.parent/"restored/trial","field.tsv"))
