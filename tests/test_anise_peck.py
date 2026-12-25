"""Snow action and enemy name interception checks."""
import json
from unittest import TestCase,skipUnless
from tools import anise_peck as q


def dispatch(image,*,peck,actor,origin,width,source=0x3350,bank=0xfd):
    # The actual Lobo entry has already checked the source bank and pointer.
    pc=0x5ea000 if peck else 0xfe9fb9
    fields={0x7e:origin,0x80:width,0x9e:actor}
    reg,y,zero,size=bank,origin,None,1
    for _ in range(64):
        if pc in (0x5ea009,0x5ea074,0x5ea026,0x5ed111,0xfe9fd0,0x5ed199,0xffee28):
            return pc
        p=pc-0xc00000 if pc>=0xc00000 else pc
        op=image[p]
        if op in (0xc0,0xc9,0xe0):
            count=size if op==0xc9 else 2
            value={0xc0:y,0xc9:reg,0xe0:source}[op]
            zero=value==int.from_bytes(image[p+1:p+1+count],"little")
            pc+=1+count
        elif op in (0xa4,0xa5):
            field=fields[image[p+1]]
            if op==0xa4:
                y=field
            else:
                reg=field
            pc+=2
        elif op==0xc2 and image[p+1]==0x30:
            size=2
            pc+=2
        elif op==0x48:
            pc+=1
        elif op in (0xf0,0xd0):
            take=zero if op==0xf0 else not zero
            pc+=2+take*int.from_bytes(image[p+1:p+2],"little",signed=True)
        elif op==0x4c:
            pc=(pc&0xff0000)+int.from_bytes(image[p+1:p+3],"little")
        elif op==0x5c:
            pc=int.from_bytes(image[p+1:p+4],"little")
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Dispatcher loop")


class SnowNames(TestCase):
    def test_strips(self):
        strip,ink,outline=q.lobo()
        self.assertEqual([len(strip),len(ink),len(outline)],[160,124,112])
        self.assertEqual((min(x for x,y in ink)+4,39-max(x for x,y in ink)),(10,10))
        self.assertFalse(ink&outline)
        for y in range(16):
            for x in range(40):
                off=y//8*80+x//8*16+y%8*2
                v=sum((strip[off+j]>>(7-x%8)&1)<<j for j in range(2))
                self.assertEqual(v,1 if (x,y)in ink else 3 if (x,y)in outline else 2*((x+y)&1))
        for upper,start,size in ((False,0x2250,80),(True,0x430,144)):
            old=b"\x44"*0x3000
            new=q.transfer(old,upper)
            self.assertEqual(old[:start],new[:start])
            self.assertEqual(old[start+size:start+512],new[start+size:start+512])
            self.assertEqual(old[start+512+size:],new[start+512+size:])

    @skipUnless(q.CART.exists(),"requires private Clove title image")
    def test_guards(self):
        before,after=q.pair_images()
        self.assertEqual(q.r.sha(after),q.SHA)
        self.assertEqual(before[0x5ea026:0x5ea06c],after[0x5ea026:0x5ea06c])
        self.assertEqual(before[0x3e9fd0:0x3e9ff1],after[0x3e9fd0:0x3e9ff1])
        for addr in (0x3d3350,0x3d0b80,0x3e9fcc,0x3fee28,0x5ea06c,0x5ea07c,0x5ed100,0x5ed200,0x5ea200):
            data=bytearray(before)
            data[addr]^=1
            with self.assertRaises(ValueError):
                q.guard(bytes(data))
        with self.assertRaisesRegex(ValueError,"Expected Clove"):
            q.apply(after)

    @skipUnless(q.CART.exists(),"requires private Clove title image")
    def test_dispatch(self):
        before,after=q.pair_images()
        for actor in range(65536):
            actual=dispatch(after,peck=True,actor=actor,origin=0x105,width=4)
            self.assertEqual(actual,{0x1597:0x5ea026,0x15a6:0x5ed111}.get(actor,0x5ea074))
        for origin in range(65536):
            actual=dispatch(after,peck=False,actor=0x1597,origin=origin,width=3)
            self.assertEqual(actual,{0x120c:0xfe9fd0,0x1107:0x5ed199}.get(origin,0xffee28))
        for actor in (0x15a6,0x1597):
            for key in ("origin","width","source","bank"):
                values=dict(origin=0x105,width=4,source=0x3350,bank=0xfd)
                values[key]^=1
                self.assertIn(dispatch(after,peck=True,actor=actor,**values),(0x5ea009,0x5ea074))
        for origin in (0x120c,0x1107):
            self.assertEqual(dispatch(after,peck=False,actor=0x15a6,origin=origin,width=3),0xffee28)
            self.assertEqual(dispatch(after,peck=False,actor=0x1597,origin=origin,width=4),0xffee28)

    @skipUnless(q.n.FROZEN.exists()and q.CART.exists(),"requires private Snow")
    def test_combination(self):
        source=q.n.FROZEN.read_bytes()
        blocks=q.combined_edits(source)
        self.assertEqual(len(blocks),30)
        self.assertEqual(sum(pc==0x3e9fcc for pc,data in blocks),1)
        self.assertEqual(q.a.k.h.yew.join(source,source,blocks),q.apply(q.CART.read_bytes()))

    @skipUnless((q.ROOT/"results.json").exists(),"requires snow captures")
    def test_capture(self):
        saved=json.loads((q.ROOT/"results.json").read_text())
        self.assertEqual(q.verify(),saved)
        self.assertEqual((saved["samples"],saved["temporary"],saved["total"]),(6280,6230,137415))
        self.assertEqual([s["margins"]for s in saved["labels"]],[[20,21],[10,10]])
