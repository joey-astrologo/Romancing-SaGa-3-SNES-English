"""Exercise both equipment label placements and stale menu bytes."""
import struct
import unittest

from tools import digits_rowan as tech, hazel_build, menu_residue, roster, rowan_crowns as crowns


class CrownLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=hazel_build.build()
        prior=roster.combine(cls.parent,tech.edits(cls.parent[1]),replacements=tech.REPLACEMENTS)
        cls.old=prior[1]
        cls.trial=roster.combine(prior,crowns.edits(cls.old),replacements=crowns.REPLACEMENTS)
        cls.image=cls.trial[1]

    def test_control_and_both_supported_layouts(self):
        self.assertEqual(crowns.apply(self.old),self.image)
        self.assertEqual(crowns.control(self.image),self.old)
        self.assertFalse(crowns.active(self.old))
        self.assertTrue(crowns.active(self.image))
        self.assertEqual(tech.control(self.parent,self.trial),self.parent[1])
        self.assertEqual(tech._comparison(self.parent[1],self.old),None)
        with self.assertRaises(ValueError):
            crowns.edits(self.image)
        with self.assertRaises(ValueError):
            crowns.control(self.old)
        with self.assertRaises(ValueError):
            crowns.active(self.parent[1])

    def test_map_keeps_a_blank_at_crown_and_moves_complete_labels(self):
        permitted={0xffdc,0xffdd,0xffde,0xffdf}
        for i,label in enumerate(("WP","MP")):
            data=0x3d73f0+64*i
            pos=0x3d7772+9*i
            self.assertEqual(self.image[data:data+64],tech.panel.tiles(label,2)[::2])
            self.assertEqual(struct.unpack_from("<3H",self.image,pos),(0x264,0x270+8*i,0x274+8*i))
            permitted.update(range(data,data+64))
            permitted.update(range(pos,pos+6))
        self.assertEqual(self.image[0x3d7290:0x3d73f0],self.old[0x3d7290:0x3d73f0])
        self.assertEqual(self.image[0x3d7370:0x3d7390],bytes(32))
        for p in permitted:
            self.assertLess(p,len(self.image))
        restored=bytearray(self.image)
        for p in permitted:
            restored[p]=self.old[p]
        self.assertEqual(restored,self.old)

    def test_changed_input_or_output_rejected(self):
        for pos in (0x3d7290,0x3d73ef,0x3d73f0,0x3d7450,0x3d76dd,0x3d7750,0x3d7774,0x3d777d,0x3d77c0):
            for image in (self.old,self.image):
                bad=bytearray(image)
                bad[pos]^=1
                with self.subTest(offset=hex(pos)),self.assertRaises(ValueError):
                    crowns.active(bad)

    def test_complete_packets_match_residue_of_both_renderers(self):
        for actor,value in (("Khalid",26),("Thomas",11)):
            for image in (self.old,self.image):
                old,new=menu_residue.hazel_to_rowan(self.parent[1],image,actor)
                prior=tech.lp._expected_panel(self.parent[1],"Loanne Noble",1,145,(10,10))
                packet=tech._panel(image,"Loanne Noble",1,145,(value,value))
                self.assertEqual(old,prior[640:1920])
                self.assertEqual(new,packet[640:1920])
                for start in (640,1280):
                    rows=[bytes(start)+p[start:1920] for p in (prior,packet)]
                    menu_residue.compare(*rows,start,(old,new),actor)
                self.assertEqual(packet[1792:2048],crowns.labels(crowns.OLD if image is self.old else crowns.WORDS))
