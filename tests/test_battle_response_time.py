"""Exercise the two guarded fast paths and preserve the original timing failures."""
from unittest import TestCase,skipUnless
from tools import battle_response as b,battle_response_items as items

ROOT=b.r.WORK/"dogwood"
TIMED=ROOT/"timed/actions"
GATE=ROOT/"gate/actions"
BASELINE="a0839c6b91a9fb30e03ba0852c346b1c57d5bd50961609f386f2a754920b5a47"


def draw(image,source,actor,cells,bank=0xfd,origin=0x0105):
    """Execute the assembled fast-path selection up to the first tile change."""
    pc=0x5e6b80
    a=zero=None
    stack=1
    for _ in range(48):
        op=image[pc]
        if op in (0xc9,0xe0,0x29):
            value=int.from_bytes(image[pc+1:pc+3],"little")
            if op==0x29:
                a&=value
            else:
                zero=(source if op==0xe0 else a)==value
            pc+=3
        elif op in (0xd0,0xf0,0x80):
            if op==0x80 or zero==(op==0xf0):
                pc+=int.from_bytes(image[pc+1:pc+2],"little",signed=True)
            pc+=2
        elif op in (0x48,0x68,0x28):
            stack+=1 if op==0x48 else -1
            pc+=1
        elif op==0xc2:
            pc+=2
        elif op==0xea:
            pc+=1
        elif op==0xa5:
            a={0x9e:actor,0x7e:origin,0x80:cells,0xac:bank}[image[pc+1]]
            pc+=2
        elif op==0x4c:
            pc=0x5e0000+int.from_bytes(image[pc+1:pc+3],"little")
        elif op==0x5c:
            if image[pc+1:pc+4]!=bytes.fromhex("da aa fe"):
                raise AssertionError("Changed fallback")
            return False,stack
        elif op==0xe6:
            if image[pc+1]!=0xaa:
                raise AssertionError("Unexpected write")
            return True,stack
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in selection")


class Timed(TestCase):
    @skipUnless((GATE/"trial/test.sfc").exists(),"requires private gate trial")
    def test_wind_and_conserve(self):
        image=(GATE/"trial/test.sfc").read_bytes()
        self.assertEqual(b.r.sha(image),b.GATE)
        for actor in range(65536):
            self.assertEqual(draw(image,0x3864,actor,7),(actor in (0x15a6,0x15b5),0))
            self.assertEqual(draw(image,0x3792,actor,6),(actor==0x1597,0))
        for source in range(65536):
            self.assertEqual(draw(image,source,0x15b5,7),(source==0x3864,0))
        for source,actor,cells in ((0x3864,0x15b5,7),(0x3864,0x15a6,7),(0x3792,0x1597,6)):
            for value in range(256):
                self.assertEqual(draw(image,source,actor,value),(value==cells,0))
                self.assertEqual(draw(image,source,actor,cells,bank=value),(value==0xfd,0))
            self.assertEqual(draw(image,source,actor,cells,origin=0x0107),(False,0))

    @skipUnless((TIMED/"results.json").exists(),"requires timed Dogwood replay")
    def test_timed(self):
        v=b.verify(TIMED,parent=items.CARTRIDGES["control"],candidate=b.TIMED,split=True)
        self.assertEqual([q["clocks"]for q in v["rows"]],[0,0,19994])
        self.assertEqual(v["timing"],dict(video_samples=141,writes=270,changed=9,max_shift=32))
        self.assertEqual(b.shortcut_checks(TIMED,parent=v["parent"],candidate=b.TIMED)["total"],
                         dict(calls=49,frames=9460,video=784))

    @skipUnless((items.ROOT/"skip_c/6/probe.tsv").exists(),"requires Snes9x item diagnostics")
    def test_rejected_item_delays(self):
        report=items.verify()
        self.assertEqual([v["first_difference"]for v in report.values()],[14324,13515])
        self.assertEqual(sum(v["frames"]for v in report.values()),14506)

    @skipUnless((items.ROOT/"skip_e/mon/states.z").exists(),"requires Monika route")
    def test_unrelated_3c92(self):
        left,early,right=[items.ROOT/k/"mon"for k in ("trial","skip_d","skip_e")]
        self.assertEqual(b.r.sha((left/"test.sfc").read_bytes()),items.CARTRIDGES["trial"])
        self.assertEqual(b.r.sha((right/"test.sfc").read_bytes()),b.WIND)
        self.assertEqual(b.wind((TIMED/"control/test.sfc").read_bytes()),(right/"test.sfc").read_bytes())
        self.assertIn(b"24650 fd3c92 1588",(left/"battle.tsv").read_bytes())
        for name in ("battle.tsv","trace.tsv","states.z"):
            self.assertEqual((left/name).read_bytes(),(right/name).read_bytes())
        self.assertNotEqual((left/"states.z").read_bytes(),(early/"states.z").read_bytes())

    @skipUnless((GATE/"trial/wind/party.z").exists(),"requires third slot Wind Dart")
    def test_real_third_attack(self):
        result=items.wind(GATE,parent=BASELINE,candidate=b.GATE)
        self.assertEqual(result,dict(name="Wind Dart",frame=11194,actor="15B5",frames=5770,
                                     margins=[27,28],ink=260,outline=237))
