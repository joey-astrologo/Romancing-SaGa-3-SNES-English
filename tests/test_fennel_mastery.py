"""Check guarded victory rendering and the two independent pair recordings."""
from unittest import TestCase,skipUnless
from shutil import which
import json

from tools import fennel_mastery as m


def dispatch(index,pointer=0x9add,bank=0xfd,origin=0x604,mode=0x10,count=10,text=0x1d,cells=7):
    """Step the assembled guard, checking the selected return target."""
    data=m.assembly()
    values={0xaa:pointer,0x7e:origin,0xac:bank,0x1e:mode,0x4b:count,0x65:text,0x42:index,0x80:cells}
    ip=0
    short=True
    for _ in range(60):
        op=data[ip]
        if op in (0x08,0x48):
            ip+=1
        elif op in (0xc2,0xe2):
            assert data[ip+1]==0x20
            short=op==0xe2
            ip+=2
        elif op==0xa5:
            a=values[data[ip+1]]
            ip+=2
        elif op in (0xa9,0xc9):
            end=ip+(2 if short else 3)
            operand=int.from_bytes(data[ip+1:end],"little")
            if op==0xa9:
                a=operand
            else:
                equal=operand==a
            ip=end
        elif op in (0xd0,0xf0):
            ip+=2+(data[ip+1]if equal==(op==0xf0)else 0)
        elif op==0x68:
            assert not short and data[ip:ip+6]==m.h("68285cdaaafe")
            return None
        elif op==0x4c:
            assert not short and data[ip:ip+3]==m.h("4ce0f7")
            return a+1
        else:
            raise AssertionError(hex(op))
    raise AssertionError("Missing mastery decision")


class Mastery(TestCase):
    @skipUnless(which("wla-65816")and which("wlalink"),"requires WLA-DX")
    def test_guards(self):
        for i in range(256):
            for n in (7,10):
                self.assertEqual(dispatch(i,cells=n),{(130,7):0xee80,(94,10):0xef00,(40,7):0xef80}.get((i,n)))
        for arg in (dict(pointer=0x9ade),dict(bank=0xfe),dict(origin=0x504),dict(mode=0),
                    dict(count=9),dict(text=0x12),dict(cells=6)):
            self.assertIsNone(dispatch(130,**arg))
        code=m.assembly()
        self.assertEqual(code[0x9e0:0x9e9],m.h("83046828a95e8303a9"))
        self.assertEqual(code[-4:],m.h("5c4ad1c2"))

    def test_tiles(self):
        for _,_,_,title,_,_ in m.META:
            points,w=m.rewards.latin.compose(title+"!",m.rewards.batch.FONT)
            self.assertLessEqual(w,104)
            self.assertEqual(min(x for x,y in points),1)
            right=max(x for x,y in points)
            self.assertEqual(max(x for x,y in points if x<right-1),right-3)
            self.assertEqual({y for x,y in points if x==right},{1,2,3,4,5,6,7,10,11})
        self.assertEqual(sum(last-start+1 for start,last in m.VISIBLE),127)

    @skipUnless((m.d.FINAL/"test.sfc").is_file(),"requires private Dill cartridge")
    def test_overlay(self):
        src=m.d.read()
        trial=m.apply(src)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual(trial[0x2d146:0x2d14a],m.h("2200ee5e"))
        self.assertEqual(src[0x5ef5d0:0x5ef620],trial[0x5ef5d0:0x5ef620])
        changes=m.recipe(m.PARAMS)
        self.assertTrue(all(a+len(block)<=b for (a,block),(b,_)in zip(changes,changes[1:])))
        self.assertTrue(all(0x5eee00<=a and a+len(block)<=0x5ef900 for a,block in changes[1:]))
        with self.assertRaises(ValueError):
            m.apply(trial)
        for p in [0x2d146,0x3d9add,0x3d2b6c,0x5ef700,0x1eee00]:
            altered=bytearray(src)
            altered[p]^=1
            with self.subTest(pc=hex(p)),self.assertRaises(ValueError):
                m.guard(altered)

    def recorded(self,root,x,y):
        report=m.verify(root,x,y)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text().count("data:image/png;base64,"),6)
        self.assertEqual((report["thomas"]["visible"],report["khalid"]["visible"]),(42,85))
        self.assertEqual((report["thomas"]["field"],report["khalid"]["field"]),(137415,24851))
        return report

    @skipUnless((m.STUDY/"results.json").exists(),"requires private standalone pair")
    def test_standalone(self):
        x=m.d.read()
        self.recorded(m.STUDY,x,m.apply(x))

    @skipUnless((m.r.WORK/"fennel/fixed/mastery/results.json").exists(),"requires private Fennel")
    def test_combined(self):
        from tools import fennel as f
        root=f.FINAL/"mastery"
        x,y=f.read("no_mastery"),f.read()
        report=self.recorded(root,x,y)
        self.assertEqual(m.campaign(f.FINAL,root,x,y,report),
                         dict(palace=["address.bin","boss.tsv","boss.z","field.tsv"],thomas=m.TRACE))
