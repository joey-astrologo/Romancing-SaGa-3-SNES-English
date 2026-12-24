"""Cartridge integration and replay invariants for Willow."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import action_willow as actions, batch, brook_storage, event_direct
from tools import latin, latest, maple_build, maple_expansion, name_entry, regression as r
from tools import relay_build, selector, storage, willow_build, willow_expansion, willow_preview


class Willow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=maple_build.build()
        cls.trial=willow_build.build(cls.parent)

    def test_combined(self):
        rom,image,report,_,events,markers=self.trial
        self.assertEqual(r.sha(image),"5a3bc92592ded848221e6151ae3125f7452c6374d8ea45190079ada50d73986e")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["willow_parent"],maple_build.MAPLE)
        self.assertEqual((report["passages"],report["willow"],len(events),len(markers)),(115,60972,52,1566))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=2987,largest=1536,spans=7,directory_slots=21,before_camp=67))
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(rom[a:b],image[a:b])

    def test_space(self):
        safe=brook_storage.candidates(self.parent,maple_build.MAPLE)
        self.assertEqual((len(safe),sum(b-a for a,b in safe)),(65,9559))
        image=self.trial[1]
        for module in willow_build.MODULES:
            for pos,data in module.edits(self.parent[1]):
                self.assertEqual(image[pos:pos+len(data)],data)
                if pos>=0x100000:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in safe),hex(pos))
        for pos in (0x3ff760,0x399e48,0x3ddfa0):
            self.assertEqual(image[pos],255)

    def test_reject_unrelated_controls(self):
        for pos in (0x2cc78,0x200):
            image=bytearray(self.parent[1])
            image[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                willow_build.rebase(self.parent,self.trial,image)

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save=(Path(tmp)/willow_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"save")
            willow_preview.publish(self.trial)
            data=(Path(tmp)/willow_preview.IPS).read_bytes()
            self.assertEqual(r.sha(data),"bc889da1fbeeb8e7fe1848696ecda294a9f0b2499bea8e9f698312203c25cc41")
            self.assertEqual(latest.apply(self.trial[0],data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"save")

    def test_action_guards(self):
        for pos in (actions.HOOK,actions.CODE,0x3d3788,0x3d363e,0x3d380a,
                    0x215e68,0x2f33fd,0x2f3bee,0x2e3a00,0x2e3c00):
            image=bytearray(self.parent[1])
            image[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                actions.edits(image)

    def test_action_strips(self):
        for _,_,_,text,cells,a,b in actions.LABELS.values():
            points,width=latin.compose(text,batch.FONT)
            outline={(x+dx,y+dy) for x,y in points for dx,dy in ((0,1),(0,-1),(1,0),(-1,0))}-points
            size=((width+7)//8)*16
            self.assertLessEqual(size,32*cells)
            for y in range(16):
                for x in range(size//2):
                    offset=(a,b)[y//8]+x//8*16+y%8*2
                    mask=128>>(x%8)
                    lo,hi=self.trial[1][offset:offset+2]
                    color=bool(lo&mask)+2*bool(hi&mask)
                    self.assertEqual(color,1 if (x,y) in points else 3 if (x,y) in outline else 2*((x+y)&1))

    def test_direct_layout_and_out_of_range_branch(self):
        old=name_entry.assemble("event_direct")
        new=name_entry.assemble("event_direct",defines=("AlignHit",))
        self.assertEqual(len(new),len(old)+1)
        # The lookup itself must keep the same address calculation and reads.
        self.assertEqual(new[:12],old[:12])
        self.assertEqual(new[13:26],old[13:26])
        self.assertEqual(new[27:43],old[27:43])
        self.assertEqual(new[43],0xea)
        self.assertEqual(new[44:],old[43:])
        for i in (12,26):
            self.assertEqual(new[i],old[i]+1)

    def test_direct_pool(self):
        cart,spans,moving=willow_expansion.relocate(self.trial,self.trial[2]["sha256"])
        self.assertEqual(r.sha(cart),"b97ed6add0f89f47b99212a249ecd4c40648c5c180bcf2dbacb9dad1dd2b7b43")
        self.assertEqual(len(cart),0x800000)
        self.assertEqual((len(spans),len(moving),sum(b-a for a,b in spans.values())),(16,430,8037))
        self.assertEqual(set(spans),set(maple_expansion.EVENTS))
        self.assertEqual(cart[0x216000:0x218000],b"\xff"*8192)
        self.assertEqual(cart[0x426000:0x427f65],self.trial[1][0x216000:0x217f65])
        self.assertEqual(cart[0x427f65:0x428000],self.trial[1][0x27f65:0x28000])
        for pos in (0xffdc,0x40ffdc):
            self.assertEqual(int.from_bytes(cart[pos+2:pos+4],"little"),sum(cart)&65535)
        rows={n:(a,b) for n,a,b in self.trial[4]}
        for n in range(selector.COUNT):
            a,b=rows.get(n,(0,0))
            bank=0x42 if n in spans else (0xc0+(a>>16) if n in rows else 0)
            self.assertEqual(event_direct.SLOT.unpack_from(cart,0x410000+5*n),(a&65535,bank,b&65535))
        with self.assertRaises(ValueError):
            willow_expansion.relocate(self.trial,maple_build.MAPLE)


class WindupFrames(unittest.TestCase):
    def test_transition_requires_paired_timing_and_all_other_bytes(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for side,cart in (("control",b"old"),("trial",b"new")):
                path=root/"video"/side
                folder=path/"menus6E6"
                source=(root/"boss/control" if side=="control" else root/"boss")/"menus6E6"
                for directory in (folder,source):
                    directory.mkdir(parents=True)
                    for name in ("trace.tsv","actions.tsv","enemy.tsv"):
                        (directory/name).write_text("sample")
                    for name,x in (("action-2",0),("enemy-2",1)):
                        (directory/(name+"-output.bin")).write_bytes(cart[x:x+1]*1024)
                (path/"sha256.txt").write_text(r.sha(cart))
                for tick in range(9456,9511):
                    ram=bytearray(65536)
                    if 9468<=tick<=9502:
                        ram[0x4200:0x4600]=cart[0:1]*1024
                    if 9471<=tick<=9505:
                        ram[0x6a00:0x6e00]=cart[1:2]*1024
                    (folder/f"{tick}.bin").write_bytes(ram)
            def verify():
                return actions.verify_transition(root,(None,b"old"),(None,b"new"))
            self.assertEqual(verify()["frames"],55)
            path=root/"video/trial/menus6E6/9468.bin"
            original=path.read_bytes()
            path.write_bytes(bytes(65536))
            with self.assertRaisesRegex(ValueError,"upload"):
                verify()
            path.write_bytes(b"1"+original[1:])
            with self.assertRaisesRegex(ValueError,"outside"):
                verify()
