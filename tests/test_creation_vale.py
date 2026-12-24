"""The roster draws a proportional English name and title without touching selection records."""
import struct
import unittest

from tools import creation_vale as roster, party_names, regression as r, status_panel


class CreationVale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent=bytearray(r.rom_bytes())
        for pos,data in status_panel.pack(status_panel.titles(parent)):
            parent[pos:pos+len(data)]=data
        cls.parent=bytes(parent)
        cls.image=roster.apply(cls.parent)

    def test_two_calls_and_page_timing(self):
        edits=dict(roster.edits(self.parent))
        self.assertEqual(list(edits),[0x59CAD,0x59CD4,0x3FFA03,0x3FFB00,0x3FFC00])
        self.assertEqual(edits[roster.NAME],bytes.fromhex("22 03 FA FF EA"))
        self.assertEqual(edits[roster.TITLE],bytes.fromhex("22 40 FA FF EA"))
        self.assertEqual(edits[roster.TIMING],struct.pack("<HH",12,7))
        self.assertEqual(self.image[roster.TITLE+5:roster.CODE],self.parent[roster.TITLE+5:roster.CODE])
        self.assertEqual(struct.unpack_from("<H",self.image,0xffde)[0],sum(self.image)&65535)

    def test_selection_order_and_masks(self):
        self.assertEqual(len(self.image),0x400000)
        self.assertEqual(len(self.image[roster.DATA:]),8*128)
        titles=status_panel.titles(self.image)
        for i,key in enumerate(roster.prompt.ROUTES[:8]):
            _,actor,age,title=struct.unpack_from("4B",self.image,roster.ROSTER+4*i)
            self.assertEqual(party_names.NAMES[actor],key)
            self.assertEqual(age,(20,22,27,33,16,20,19,24)[i])
            self.assertEqual(title,roster.TITLES[i])
            start=roster.DATA+128*actor
            self.assertEqual(self.image[start:start+128],status_panel.tiles(key,4)[::2])
            address,size=struct.unpack_from("<HH",self.image,status_panel.TABLE+10*title)
            data=self.image[0x3D0000+address:0x3D0000+address+size]
            self.assertEqual(data.ljust(256,b"\0"),status_panel.tiles(titles[title],8)[::2])

    def test_reject_storage_and_source_drift(self):
        for pos in (*dict(roster.edits(self.parent)),roster.ROSTER,0x3D1480,0x3FFFFF,
                    status_panel.TABLE,0x3D9F30):
            modified=bytearray(self.parent)
            modified[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                roster.edits(modified)
