"""English character setup checks for remaster order, local reads and tile boundaries."""
import json
import struct
import unittest

from tools import creation_grove as setup, creation_vale as roster, party_names, regression as r, status_panel


class CreationGrove(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent=bytearray(r.rom_bytes())
        for pos,data in status_panel.pack(status_panel.titles(parent)):
            parent[pos:pos+len(data)]=data
        cls.parent=roster.apply(parent)
        cls.trial=setup.apply(cls.parent)

    def test_local_changes_and_delays(self):
        spans=setup.edits(self.parent)
        self.assertEqual(spans,sorted(spans))
        for (address,blob),(following,_) in zip(spans,spans[1:]):
            self.assertLessEqual(address+len(blob),following)
        self.assertEqual(self.parent[0x598BD:setup.CODE],self.trial[0x598BD:setup.CODE])
        self.assertEqual(self.parent[setup.LABELS+1024:],self.trial[setup.LABELS+1024:])
        self.assertEqual(self.trial[setup.TIMING:setup.TIMING+9],bytes((5,2,16,5,6,3,5,10,8)))
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)
        self.assertEqual(len(self.trial),0x400000)

    def test_default_sign_and_weapon_indices(self):
        for actor,pair in enumerate(((0,0),(3,2),(0,6),(4,5),(3,0),(2,4),(1,4),(4,1))):
            self.assertEqual(self.trial[0x3E0628+48*actor:0x3E062B+48*actor:2],bytes(pair))
        self.assertEqual(self.trial[0x3E963B:0x3E9649],bytes((0,1,2,3,4,1,2,3,4,5,6,7,0,8)))

    def test_masks_and_highlight_width(self):
        stars=("Artemis","Athena","Zeus","Ares","Hermes")
        roles=("Hunters","Scholars","Monarch","Warriors","Traders")
        for i,(sign,role) in enumerate(zip(stars,roles)):
            offset=struct.unpack_from("<H",self.trial,setup.OFFSETS+2*i)[0]
            self.assertEqual(offset,224*i)
            row=setup.STARS+offset
            self.assertEqual(self.trial[row:row+224],
                             (status_panel.tiles(sign,4)+status_panel.tiles(role,3))[::2])
            self.assertEqual(self.trial[row+96:row+128],bytes(32))
        self.assertEqual(self.trial[0x598BC],3)
        self.assertEqual(self.trial[0x59414],3)
        self.assertEqual(struct.unpack_from("<H",self.trial,0x59428)[0],192)
        # Native SFC order places Shortsword before Spear.
        gear=("Sword","Greatsword","Axe","Club","Shortsword","Spear","Bow","Martial Skill","None")
        for i,text in enumerate(gear):
            row=setup.WEAPONS+128*i
            self.assertEqual(self.trial[row:row+128],status_panel.tiles(text,4)[::2])

    def test_prompt_replacement_and_field_tilemap(self):
        self.assertEqual(struct.unpack_from("<H",self.trial,0x591D1)[0],22*64)
        self.assertEqual(struct.unpack_from("<H",self.trial,0x5939C)[0],10*64)
        for address,cells,text in ((0x5912C,2,"Name"),(0x590E9,3,"Gender"),(0x5910E,1,"M"),
                                   (0x59118,1,"F"),(0x59171,2,"Title"),(0x593F3,2,"Star")):
            tile=struct.unpack_from("<H",self.trial,address)[0]
            offset=8*(tile-0x208)
            self.assertGreaterEqual(offset,320)
            self.assertLessEqual(offset+cells*32,704)
            start=setup.LABELS+offset
            self.assertEqual(self.trial[start:start+cells*32],status_panel.tiles(text,cells)[::2])

    def test_walk_references(self):
        poses=json.loads((r.TEST/"creation_grove_poses.json").read_text())
        self.assertEqual(set(poses),set(party_names.NAMES))
        for frames in poses.values():
            self.assertEqual(len(set(frames)),3)
            for digest in frames:
                self.assertEqual(len(bytes.fromhex(digest)),32)

    def test_reject_modified_sources(self):
        for address in (0x58AC7,0x598BC,0x3D1480,0x3E0628,0x3E9648,roster.DATA,status_panel.TABLE,
                        setup.CODE,setup.OFFSETS,setup.TIMING,setup.WEAPONS,setup.STARS,setup.LABELS+1023):
            damaged=bytearray(self.parent)
            damaged[address]^=1
            with self.subTest(address=address),self.assertRaises(ValueError):
                setup.edits(damaged)
