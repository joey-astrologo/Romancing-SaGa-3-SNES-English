"""Preserve the army simulation and keep the 85D timing diagnostic isolated."""
import unittest
from tools import army_next as a


class ArmyNext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=a.pine_radom.ROOT/"test.sfc"
        pine=a.pine_radom.pine
        cls.parent=path.read_bytes() if path.exists() else a.pine_radom.build(pine.build(pine.forest.control()))
        cls.image=a.build(cls.parent)
        cls.info=a.compile_events()

    def test_text_and_native_controls(self):
        pages=a.layout()
        self.assertEqual(" ".join(pages[62031][0]),"There's only one man we're after: Baron Godwin. Let's be off!")
        self.assertEqual(self.parent[0x3c324b:0x3c324f],bytes.fromhex("4a304afd"))
        self.assertEqual(self.image[self.info["baron"]-2:self.info["godwin"]],bytes.fromhex("4afd4a30"))
        self.assertEqual(self.info["speech"][:12],self.parent[0x3c3238:0x3c3244])
        self.assertEqual(self.image[self.info["final"]+1:0x533480],self.parent[0x3c325c:0x3c327d])
        self.assertEqual((self.info["first"],self.info["final"]),(0x533446,0x53345e))
        self.assertEqual([self.image[p] for p in (0x533446,0x53345e)],[0x2c,0x2c])
        self.assertEqual(self.info["masks"],a.name_window.default_masks("Baron Godwin.",a.batch.FONT,5)+bytes(128))
        self.assertLessEqual(max(map(a.batch.width,pages[62031][0])),128)

    def test_only_the_victory_suffix(self):
        self.assertEqual(a.r.sha(self.image),a.SHA)
        self.assertEqual(self.image[0x3c3106:0x3c3238],self.parent[0x3c3106:0x3c3238])
        self.assertEqual(self.image[0x3c3238:0x3c323a],bytes.fromhex("4f5c"))
        self.assertEqual(self.image[0x3c323a:0x3c32c7],self.parent[0x3c323a:0x3c32c7])
        self.assertEqual(self.image[0x533000:0x533400],self.parent[0x533000:0x533400])
        self.assertEqual(len(self.info["bits"]),16)
        restored=bytearray(self.image)
        for pc in self.info["bits"]:
            i,bit=divmod(pc-0x530000,8)
            self.assertTrue(0x680<=i<0x690 and restored[0x540000+i]&(1<<bit))
            restored[0x540000+i]^=1<<bit
        for p,q in ((0x3c3238,0x3c323a),(0x532c55,0x532c59),(0x532d3d,0x532d41),
                    (0x533400,0x533480),(0x533800,0x53399a),(0x533a00,0x533bc0)):
            restored[p:q]=self.parent[p:q]
        self.assertEqual(a.prev.inventory_heading.checksum(restored),self.parent)
        with self.assertRaises(ValueError):
            a.build(self.image)

    def test_sitrep_is_a_separate_image(self):
        trial=a.build(self.parent,report=True)
        self.assertEqual(a.r.sha(trial),a.DIAGNOSTIC)
        self.assertEqual(trial[0x3c3286:0x3c3288],bytes.fromhex("4f5c"))
        self.assertEqual(self.image[0x3c3286:0x3c3288],bytes.fromhex("20e1"))
        self.assertFalse(self.info["report"])
        self.assertEqual([len(page) for page in a.layout()[62067]],[2,4])
        self.assertEqual(len(a.compile_events(report=True)["bits"]),75)
        self.assertEqual(a.inputs(early=True)[0],a.inputs(True,early=True)[0])
        self.assertEqual([i+a.FIRST for i,(x,y) in enumerate(zip(a.inputs()[0],a.inputs(early=True)[0])) if x!=y],
                         list(range(39525,39530)))

    @unittest.skipUnless((a.ROOT/"evidence/results.json").exists(),"Private battle replays required")
    def test_paired_coverage(self):
        folder=a.ROOT/"evidence"
        result=a.verify(folder,self.parent,self.image)
        self.assertEqual(result["guards"],816)
        self.assertEqual(result["markers"],1286)
        self.assertEqual(result["samples"],229379)
        field=result["field"]
        self.assertEqual(field["frames"],49130)
        self.assertEqual(field["battle_frames"],18347)
        self.assertEqual(field["idle"],50997)
        self.assertEqual(field["pixels"],[1094,876])
        self.assertEqual(field["translated"],[(50306,50554),(50564,50909)])
        self.assertEqual((field["baron"],field["godwin"]),(50296,50300))
        self.assertEqual(result["diagnostic"]["first_party_change"],42604)
        self.assertEqual(result["diagnostic"]["pixels"],[1139,2746])
        self.assertEqual((folder/"index.html").read_text(),a.gallery(folder))
        with self.assertRaises(ValueError):
            a.verify_pair(folder,candidate=a.DIAGNOSTIC)
