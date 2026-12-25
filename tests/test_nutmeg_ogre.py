"""Enemy-name routing, masks and title-only video on Nutmeg."""
import json
from unittest import TestCase,skipUnless

from tools import nutmeg_ogre as n


def dispatch(image,source,actor=0x1597,origin=0x1307,width=3,bank=0xfd):
    # Start after C2:C9E2 has ruled out the independent rooftop names.
    pc=0xffecb6
    y=carry=zero=None
    for _ in range(64):
        if pc in (0xffecc0,0xfe9fb9,0x5e6c20,0xffece0,0x5ea56c,0x5eb04c):
            return pc
        off=pc-0xc00000 if pc>=0xc00000 else pc
        op=image[off]
        if op in (0xc0,0xe0,0xc9):
            reg={0xc0:y,0xe0:source,0xc9:bank}[op]
            size=1 if op==0xc9 else 2
            value=int.from_bytes(image[off+1:off+size+1],"little")
            zero,carry=reg==value,reg>=value
            pc+=1+size
        elif op==0xa4:
            y={0x7e:origin,0x80:width,0x9e:actor}[image[off+1]]
            pc+=2
        elif op==0x4c:
            pc=(pc&0xff0000)+int.from_bytes(image[off+1:off+3],"little")
        elif op==0x5c:
            pc=int.from_bytes(image[off+1:off+4],"little")
        elif op==0xea:
            pc+=1
        elif op in (0xf0,0xd0,0xb0,0x90,0x80):
            condition={0xf0:zero,0xd0:not zero,0xb0:carry,0x90:not carry,0x80:True}[op]
            pc+=2+int.from_bytes(image[off+1:off+2],"little",signed=True)*condition
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in enemy dispatch")


class EvilOgre(TestCase):
    def test_masks(self):
        old=n.pixels()
        new=n.pixels(True)
        self.assertEqual(old[:2],(52,(2,3)))
        self.assertEqual(new[:2],(60,(6,7)))
        for mask,shifted in zip(old[2:],new[2:]):
            self.assertEqual({(x+4,y)for x,y in mask},shifted)
        self.assertEqual([len(n.tiles(w))for w in (False,True)],[320,384])
        original=bytes([0x77])*0x3800
        for w in (False,True):
            data=n.transfer(original,w)
            self.assertEqual(len(data),len(original))
            self.assertEqual(data[:0x24a0],original[:0x24a0])
            self.assertEqual(data[0x2b00:],original[0x2b00:])

    @skipUnless(n.CART.exists(),"requires private Nutmeg")
    def test_overlay(self):
        old=n.CART.read_bytes()
        slim,roomy=[n.apply(old,wide=w)for w in (False,True)]
        self.assertEqual(slim[0x5eb030:0x5eb04c],roomy[0x5eb030:0x5eb04c])
        self.assertEqual((n.r.sha(slim),n.r.sha(roomy)),(n.NARROW,n.WIDE))
        with self.assertRaisesRegex(ValueError,"Expected Nutmeg"):
            n.apply(roomy)
        for new in (slim,roomy):
            self.assertEqual(old[0x5eaa00:0x5eae00],new[0x5eaa00:0x5eae00])
            self.assertEqual(old[0x3fecc0:0x3fecd6],new[0x3fecc0:0x3fecd6])
            self.assertEqual(old[0x16b1b8:0x16b1ef],new[0x16b1b8:0x16b1ef])
            self.assertEqual(dispatch(new,0xb80),0xfe9fb9)
            self.assertEqual(dispatch(new,0x1080),0xffecc0)
            self.assertEqual(dispatch(new,0x1178,origin=0x1504,width=8),0x5ea56c)
            self.assertEqual(dispatch(new,0x1200,origin=0x190b),0xffece0)
            self.assertEqual(dispatch(new,0x1200,origin=0xa0b),0x5e6c20)
            for source in range(65536):
                self.assertEqual(dispatch(new,source),0x5eb04c if source==0xb78 else dispatch(old,source))
        for key,value in (("actor",0x1597),("origin",0x1307),("bank",0xfd),("width",3)):
            for val in range(256 if key=="bank"else 65536):
                self.assertEqual(dispatch(slim,0xb78,**{key:val}),0x5eb04c if val==value else 0xffecc0)
        for origin in range(65536):
            self.assertEqual(dispatch(old,0x1200,origin=origin),dispatch(roomy,0x1200,origin=origin))

    @skipUnless((n.ROOT/"results.json").exists(),"requires private Nutmeg comparisons")
    def test_recordings(self):
        reports=[n.verify(wide=wide)for wide in (False,True)]
        self.assertEqual(reports,json.loads((n.ROOT/"results.json").read_text()))
        for data,width,margins in zip(reports,(52,60),([2,3],[6,7])):
            self.assertEqual(data["panel"],dict(ink=235,outline=234,width=width,margins=margins))
            self.assertEqual(data["palace"],dict(fields=24851,temporary=1316,transfers=184,frames=6684,
                                                  visible=160,pictures=[66078,68671,69349,70191,70706]))
            self.assertEqual(data["forest"],54517)
            self.assertEqual(data["observations"],214590)
            self.assertEqual(data["commands"],174000)
            self.assertEqual(data["probes"],dict(frames=11200,master_delta=[0,0,0],reject=[408,362]))

    @skipUnless((n.ROOT/"da4/dump/field.tsv").exists(),"requires rejected street experiment")
    def test_wide_hook_rejected(self):
        path=n.ROOT/"da4"
        self.assertEqual(n.r.sha((path/"test.sfc").read_bytes()),"8e48b4c9221a2ea4a33db450a49f883e4b2393056fe4bcfc02816442f9d87067")
        logs=[(p/"field.tsv").read_text().splitlines()for p in (n.CONTROL/"palace",path/"dump")]
        self.assertEqual(next(int(x.split()[0])for x,y in zip(*logs)if x!=y),53369)
        self.assertEqual(next(int(x.split()[0])for x,y in zip(*logs)if x.split()[:12]!=y.split()[:12]),54583)
