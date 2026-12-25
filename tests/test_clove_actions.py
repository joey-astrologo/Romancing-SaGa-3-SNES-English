"""Attacker row isolation and controller evidence for the private Clove trial."""
import json
from unittest import TestCase,skipUnless

from tools import clove_actions as n


def dispatch(image,source,actor,origin,cells,bank=0xfd):
    # Execute only the branches guarding the new lower-name destinations.
    pc=0xffecb6
    zero=carry=y=None
    targets={0x5eb3c5,0xfe9fb9,0xffece0,0x5ea56c,0x5eb04c,0x5e6c37}
    targets.update(0x5e0000+p[4]for p in n.PANELS)
    for _ in range(110):
        if pc in targets:
            return pc
        ix=pc-0xc00000 if pc>=0xc00000 else pc
        op=image[ix]
        if op in (0xc0,0xe0,0xc9):
            value={0xc0:y,0xe0:source,0xc9:bank}[op]
            size=1 if op==0xc9 else 2
            operand=int.from_bytes(image[ix+1:ix+size+1],"little")
            zero,carry=value==operand,value>=operand
            pc+=1+size
        elif op==0xa4:
            y={0x7e:origin,0x80:cells,0x9e:actor}[image[ix+1]]
            pc+=2
        elif op==0x4c:
            pc=(pc&0xff0000)+int.from_bytes(image[ix+1:ix+3],"little")
        elif op==0x5c:
            pc=int.from_bytes(image[ix+1:ix+4],"little")
        elif op==0xea:
            pc+=1
        elif op in (0xf0,0xd0,0xb0,0x90,0x80):
            take={0xf0:zero,0xd0:not zero,0xb0:carry,0x90:not carry,0x80:True}[op]
            pc+=2+take*int.from_bytes(image[ix+1:ix+2],"little",signed=True)
        else:
            raise AssertionError((hex(pc),hex(op)))
    raise AssertionError("Loop in name guard")


class CloveActions(TestCase):
    def test_art(self):
        margins={0xc80:(20,21),0x1080:(24,25),0xf00:(15,15),0x1200:(17,17),0x1100:(27,28)}
        for i,(source,_,_,_,_,_,dest,width,left,opening)in enumerate(n.PANELS):
            gap,ink,outline=n.layout(i)
            self.assertEqual(gap,margins[source])
            self.assertFalse(ink&outline)
            self.assertEqual(min(x for x,y in ink)+dest%512//2,left+gap[0])
            self.assertEqual(max(x for x,y in ink)+dest%512//2,left+opening-gap[1]-1)
            strip=n.tiles(i)
            self.assertEqual(len(strip),4*width)
            for y in range(16):
                for x in range(width):
                    k=y//8*2*width+x//8*16+y%8*2
                    actual=sum(((strip[k+b]>>(7-x%8))&1)<<b for b in (0,1))
                    self.assertEqual(actual,1 if (x,y)in ink else 3 if (x,y)in outline else 2*((x+y)&1))
            initial=bytes([0x33])*0x3800
            final=n.transfer(initial,i)
            start=dest-0x8200
            self.assertEqual(initial[:start],final[:start])
            for offset in (0,512):
                dst=start+offset
                half=offset//512*2*width
                self.assertEqual(final[dst:dst+2*width],strip[half:half+2*width])
                self.assertEqual(final[dst+2*width:dst+512],initial[dst+2*width:dst+512])
            self.assertEqual(final[start+1024:],initial[start+1024:])

    @skipUnless(n.CART.exists()and n.FROZEN.exists(),"requires private images")
    def test_guards(self):
        source,trial=n.pair_images()
        self.assertEqual(n.r.sha(trial),n.ALIGNED)
        self.assertEqual(source[0x5ec000:0x5ecb00],trial[0x5ec000:0x5ecb00])
        self.assertEqual(source[0x5eb030:0x5eb300],trial[0x5eb030:0x5eb300])
        self.assertEqual(source[0x3fecc4:0x3fed00],trial[0x3fecc4:0x3fed00])
        self.assertEqual(source[0x5ea000:0x5eb300],trial[0x5ea000:0x5eb300])
        with self.assertRaisesRegex(ValueError,"Expected Clove Snow"):
            n.snow(trial)
        self.assertEqual(trial[0x3fee28:0x3fee38],source[0x3fecc0:0x3fecd0])
        self.assertEqual(trial[0x3e9fcc:0x3e9fd0],bytes.fromhex("5c28eeff"))
        self.assertEqual(trial[0x3e9fb9:0x3e9fcc],source[0x3e9fb9:0x3e9fcc])
        self.assertEqual(trial[0x3e9fd0:0x3e9ff0],source[0x3e9fd0:0x3e9ff0])
        rejected=n.snow(source)
        self.assertEqual(n.r.sha(rejected),n.SNOW_TRIAL)
        for case in n.PANELS:
            args=case[:4]
            self.assertEqual(dispatch(trial,*args),0x5e0000+case[4])
            for off in range(4):
                changed=list(args)
                changed[off]^=1
                self.assertEqual(dispatch(trial,*changed),0x5eb3c5)
            for bank in range(256):
                if bank!=0xfd:
                    self.assertEqual(dispatch(trial,*args,bank),0x5eb3c5)
        self.assertEqual(dispatch(trial,0x1178,0x1597,0x1504,8),0x5ea56c)
        self.assertEqual(dispatch(trial,0x1200,0x15a6,0x190b,4),0xffece0)
        self.assertEqual(dispatch(trial,0x1200,0x15b5,0xa0b,4),0x5e6c37)
        self.assertEqual(dispatch(trial,0xb80,0x1597,0x120c,3),0xfe9fb9)
        self.assertEqual(dispatch(trial,0xb80,0x1597,0x1107,3),0xfe9fb9)
        for record in range(0x0a80,0x1480,8):
            found=dispatch(trial,record,0x15a6,0x1909,7)
            if found in (0x5eb710,0x5ecd00):
                self.assertIn(record,(0x1080,0x1100))
            else:
                self.assertIn(found,(0x5eb3c5,0xfe9fb9))
        self.assertEqual(dispatch(trial,0xb78,0x1597,0x1307,3),0x5eb3c5)
        self.assertEqual(dispatch(trial,0x1200,0x15c4,0x1604,4),0x5eb3c5)
        self.assertEqual(dispatch(trial,0xf00,0x1597,0x120b,5),0x5eb3c5)

    @skipUnless(n.CART.exists()and n.FROZEN.exists(),"requires private images")
    def test_ogre_choices(self):
        source,trial=n.pair_images()
        base=n.CART.read_bytes()
        join=n.a.k.h.yew.join
        for wide in (False,True):
            other=n.ogre.edits(base,wide=wide)
            both=join(trial,base,other)
            self.assertEqual(join(join(source,base,other),source,n.aligned_edits(source)),both)
            self.assertEqual(dispatch(both,0xb78,0x1597,0x1307,3),0x5eb04c)
            for p in n.PANELS:
                self.assertEqual(dispatch(both,*p[:4]),0x5e0000+p[4])

    @skipUnless((n.FAST/"results.json").exists(),"requires the private paired recordings")
    def test_recordings(self):
        images=n.pair_images()
        report=json.loads((n.FAST/"results.json").read_text())
        self.assertEqual(report["trial"],n.ALIGNED)
        self.assertEqual(report["base"],n.SNOW)
        self.assertEqual(n.probes((n.FAST/"control",n.FAST/"trial"),images),report["mesen"])
        for key,(count,visible,drift)in {"thomas":(11,345,6979),"khalid":(4,128,1459)}.items():
            section=report[key]
            self.assertEqual((section["panels"],section["visible"],section["changed"]),(count,visible,drift))
            self.assertEqual((section["buffers"],section["video"],section["phase"]),n.WINDOWS[key])
        for key in ("items","openings"):
            self.assertEqual(report[key],8 if key=="items"else 6)
