"""Pin the combined build, isolated controls, script boundaries and the opening trace."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import batch, brook_storage, cedar_build, cedar_preview, compatibility, grove_build, latest
from tools import latin, regression as r, relay_build, storage, target_cedar, target_grove


class CedarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = grove_build.build()
        cls.trial = cedar_build.build(cls.parent)

    def test_combined(self):
        rom,image,report,_,events,markers = self.trial
        self.assertEqual(r.sha(image),"42d6ff46c06e8547ed7eca6fe160a62b5d26240d655e9cc1d2711ba044a53a1c")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["cedar_parent"],cedar_build.GROVE)
        self.assertEqual((report["passages"],report["cedar"],len(events),len(markers)),
                         (113,60902,52,1527))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3123,largest=1536,spans=7,directory_slots=21,before_camp=203))
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(rom[a:b],image[a:b])

    def test_graphics_space_and_controls(self):
        safe = brook_storage.candidates(self.parent,cedar_build.GROVE)
        self.assertEqual((len(safe),sum(b-a for a,b in safe)),(18,6923))
        for gap,length in self.parent[2]["script_gaps"]:
            start = int(gap,16)
            self.assertFalse(any(a<start+length and b>start for a,b in safe))
        for module in cedar_build.MODULES:
            control = cedar_build.control(self.parent,self.trial,module)
            self.assertNotEqual(control,self.trial[1])
            for p,blob in module.edits(control):
                self.assertEqual(control[p:p+len(blob)],self.parent[1][p:p+len(blob)])
                self.assertEqual(self.trial[1][p:p+len(blob)],blob)
                if p>=0x100000:
                    self.assertTrue(any(a<=p and p+len(blob)<=b for a,b in safe),hex(p))

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = (Path(tmp)/cedar_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"save")
            cedar_preview.publish(self.trial)
            patch_data = (Path(tmp)/cedar_preview.IPS).read_bytes()
            self.assertEqual(r.sha(patch_data),"1a30e1a24e50382cdb8363e22fa677facabf30dab1a0f499aed5bf6cd6b291c0")
            self.assertEqual(latest.apply(self.trial[0],patch_data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"save")

    def test_reward_timing_and_place(self):
        steps = []
        for line in (r.TEST/"cedar-reward.tsv").read_text().splitlines():
            frame,pc,code,*rest = line.split()
            steps.append((int(frame),int(pc,16),int(code,16),*rest))
        validate = compatibility.cedar_reward
        seen = self.trial[5]
        draws = validate(steps,seen)
        self.assertEqual(len(draws),58)
        for frame in (6305,6328,6332,6379,6382,6385,6392):
            bad = [(f+int(f==frame),*row) for f,*row in steps]
            with self.subTest(frame=frame),self.assertRaises(ValueError):
                validate(bad,seen)
        with self.assertRaises(ValueError):
            validate(steps,seen-{min(draws)})
        with self.assertRaises(ValueError):
            validate([(f,pc+int(pc==0x7ED56D),*row) for f,pc,*row in steps],seen)

    def test_previous_dialogue_moves_without_moving_ram(self):
        steps = []
        for line in (r.TEST/"grove-reply.tsv").read_text().splitlines():
            frame,pc,code,*rest = line.split()
            pos = int(pc,16)
            steps.append((int(frame),pos-(210 if pos>>16==0xED else 0),int(code,16),*rest))
        seen = self.trial[5]
        validate = compatibility.grove_exchange
        self.assertEqual(len(validate(steps,seen,shift=-210)),77)
        with self.assertRaises(ValueError):
            validate(steps,seen)
        with self.assertRaises(ValueError):
            validate([(f,pc-(210 if pc>>16==0x7E else 0),*row) for f,pc,*row in steps],seen,shift=-210)

    def test_target_guards(self):
        image = self.parent[1]
        for offset in (0x3d0ef8,0x3d12b0,target_grove.HOOK,target_grove.CODE,
                       target_cedar.CODE,0x2a4e60,0x21ff9f):
            bad = bytearray(image)
            bad[offset] ^= 1
            with self.subTest(offset=offset),self.assertRaises(ValueError):
                target_cedar.edits(bad)

    def test_target_tiles(self):
        image = self.trial[1]
        self.assertEqual(image[0x244db:0x244df],bytes.fromhex("22 80 4d ea"))
        for source,text,width,start in ((0x3d0ef8,"Gwayne",80,0x2a4e60),
                                        (0x3d12b0,"Abyssal Naga",88,0x21fe20)):
            self.assertEqual(self.parent[1][source:source+8],image[source:source+8])
            half = 2*width+16
            ink = set()
            outline = set()
            for y in range(16):
                for x in range(width):
                    pos = start+(y//8)*half+16+(x//8)*16+2*(y%8)
                    mask = 128>>(x%8)
                    if image[pos]&mask:
                        (outline if image[pos+1]&mask else ink).add((x,y))
            expected,_ = latin.compose(text,batch.FONT)
            self.assertEqual(ink,expected)
            self.assertEqual(outline,{(x+i,y+j) for x,y in expected
                                     for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-expected)

    def test_setup_discards_high_bytes(self):
        from tools import cedar_storage
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for key,cart,high in (("grove",self.parent,"FF"),("cedar",self.trial,"A0")):
                folder = root/key
                folder.mkdir()
                (folder/"sha256.txt").write_text(r.sha(cart[1]))
                (folder/"ranges.tsv").write_text("26ED08 26ED09\n399E48 399E49\n")
                (folder/"access.tsv").write_text("605 F99E48\n693 E6ED08\n")
                (folder/"trace.tsv").write_text("850\tdone\t7\n")
                (folder/"edges.tsv").write_text("605 E6E2F0 045F 037E FF00 00\n605 E6E2F3 045F 037E 0000 00\n"
                    f"693 E6E333 047F 08FE {high}00 00\n693 E6E336 047F 08FE 0000 00\n")
            validate = cedar_storage.verify
            self.assertEqual(validate(root,self.parent,self.trial),[(605,0xf99e48),(693,0xe6ed08)])
            for file,src,dest in (("access","693","694"),("access","E6ED08","E6ED08\n693 E6ED09"),
                                  ("edges","A000","FF00"),("edges","08FE 0000","08FE A000"),
                                  ("edges","045F","0460"),("edges","037E 0000 00","037E 0000 20")):
                path = root/"cedar"/(file+".tsv")
                original = path.read_text()
                path.write_text(original.replace(src,dest))
                with self.subTest(dest=dest),self.assertRaises(ValueError):
                    validate(root,self.parent,self.trial)
                path.write_text(original)
            for pos in (0x26e2f0,0x26e333,0x26e336):
                bad = bytearray(self.trial[1])
                bad[pos] ^= 1
                (root/"cedar/sha256.txt").write_text(r.sha(bad))
                with self.assertRaisesRegex(ValueError,"mask or store"):
                    validate(root,self.parent,(None,bad))
