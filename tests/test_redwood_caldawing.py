"""Isolated enemy label coverage and a rejected timing variant."""

from unittest import TestCase,skipUnless
import json
import zlib

from tools import redwood_caldawing as b


def dispatch(image,source,actor=0x1597,origin=0x1504,width=8,bank=0xfd):
    pc=0xffecb6
    carry=zero=y=None
    for _ in range(25):
        if pc in (0xffecc0,0xffecd0,0x5ea56c):
            return pc
        off=pc-0xc00000 if pc>=0xc00000 else pc
        op=image[off]
        if op in (0xc0,0xe0,0xc9):
            reg={0xc0:y,0xe0:source,0xc9:bank}[op]
            n=1 if op==0xc9 else 2
            value=int.from_bytes(image[off+1:off+n+1],"little")
            zero,carry=reg==value,reg>=value
            pc+=1+n
        elif op==0xa4:
            y={0x7e:origin,0x80:width,0x9e:actor}[image[off+1]]
            pc+=2
        elif op==0x5c:
            pc=int.from_bytes(image[off+1:off+4],"little")
        elif op==0xea:
            pc+=1
        elif op in (0xf0,0xd0,0xb0):
            condition={0xf0:zero,0xd0:not zero,0xb0:carry}[op]
            pc+=2+int.from_bytes(image[off+1:off+2],"little",signed=True)*condition
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in actor reader")


class EnemyName(TestCase):
    def test_tiles(self):
        self.assertEqual(len(b.strip()),448)
        self.assertEqual(b.a.b.layout("Caldawing",112)[0],(31,32))

    @skipUnless(b.CART.exists(),"requires the private two-title trial")
    def test_guard(self):
        base=b.CART.read_bytes()
        trial=b.apply(base)
        with self.assertRaisesRegex(ValueError,"Expected the two-title"):
            b.apply(trial)
        with self.assertRaisesRegex(ValueError,"Unrelated name"):
            b.pair_images(base,base)
        self.assertEqual(b.r.sha(trial),b.SHA)
        for ptr in range(65536):
            self.assertEqual(dispatch(trial,ptr),0x5ea56c if ptr==0x1178 else dispatch(base,ptr))
        for key,match in (("bank",0xfd),("actor",0x1597),("origin",0x1504),("width",8)):
            for v in range(256 if key=="bank" else 65536):
                self.assertEqual(dispatch(trial,0x1178,**{key:v}),0x5ea56c if v==match else 0xffecc0)

    @skipUnless((b.ROOT/"results.json").exists(),"requires private enemy recordings")
    def test_evidence(self):
        report=b.verify()
        self.assertEqual(report,json.loads((b.ROOT/"results.json").read_text()))
        self.assertEqual(report["panel"],dict(name="Caldawing",margins=[31,32],ink=285,outline=252))
        self.assertEqual([p["master_delta"]for p in report["probes"].values()],[[0,0],[0,0],[0]])
        self.assertEqual(report["khalid"]["frames"],76480)
        self.assertEqual(sum(x["observations"]for x in report["routes"]),214590)
        self.assertEqual(sum(x["commands"]for x in report["routes"]),174000)
        self.assertEqual(sum(len(x["turns"])for x in report["routes"]),53)
        self.assertEqual(sum(x["temporary"]for x in report["routes"]),69)
        self.assertEqual(report["forest"],54517)

    @skipUnless((b.ROOT/"c/camp/ellen/WWWWWWWW/fight.z").exists(),"requires rejected private timing probe")
    def test_wait_order(self):
        folders=[d/"camp/ellen/WWWWWWWW"for d in (b.a.ROOT/"trial",b.ROOT/"c",b.ROOT/"post")]
        self.assertEqual(b.r.sha((folders[1]/"test.sfc").read_bytes()),b.EARLY)
        stride=sum(n for _,n in b.a.k.SLICES)
        offset=(26588-8000)*stride+1553
        values=[zlib.decompressobj().decompress((p/"fight.z").read_bytes(),offset+1)[offset]for p in folders]
        self.assertEqual(values,[27,26,27])


class NativeDefend(TestCase):
    @skipUnless((b.ROOT/"light/shift/test/third/defend/sha256.txt").exists(),"requires private Cinnamon study")
    def test_native_light(self):
        images=[(b.r.WORK/"cinnamon/trial"/(label+".sfc")).read_bytes()for label in ("no-bird","test")]
        self.assertEqual(b.verify_light(b.ROOT/"light",*images),dict(samples=27,phases=4,runs=8))
        self.assertTrue(set(b.NATIVE_END.values()).isdisjoint(b.a.LIGHT.values()))
