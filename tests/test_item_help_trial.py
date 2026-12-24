"""Static menu dispatch, private image guards and actual pixel comparisons."""
import unittest
from PIL import Image

from tools import item_help_trial as t


class ItemHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=t.r.rom_bytes()
        cls.data=t.records(cls.rom)

    def test_native_sources(self):
        rows=self.data
        self.assertEqual(len(rows),30)
        self.assertEqual(set(rows),set(range(8))|set(range(224,238))|set(range(239,246))|{254})
        self.assertEqual(rows[0]["native"],[(0x6236,10),(0x6247,4)])
        self.assertEqual(rows[0]["en"],"Potion, 1-Handed\nRestores HP slightly. Cures poison.")
        self.assertEqual(rows[233]["slot"],rows[239]["slot"])
        self.assertNotEqual(rows[233]["en"],rows[239]["en"])
        with self.assertRaises(ValueError):
            t.slot_for(self.rom,255)
        bad=bytearray(self.rom)
        bad[0x3e95c3]^=1
        with self.assertRaises(ValueError):
            t.records(bad)

    def test_prose_fidelity(self):
        keep=[k for k,v in self.data.items() if v["lines"]]
        self.assertEqual(set(self.data)-set(keep),{3,4,5,6,7,240})
        for k in keep:
            row=self.data[k]
            self.assertEqual(" ".join(row["lines"]),row["en"].replace("\n"," "))
            self.assertTrue(all(max(x for x,y in t.bold(line))<208 for line in row["lines"]))
        self.assertEqual(len(t.pack(self.data)),10688)
        with self.assertRaises(ValueError):
            t.split(163,"Creates a barrier.")
        changed=dict(self.data)
        changed[239]=dict(changed[239],lines=("Creates","a barrier."))
        with self.assertRaises(ValueError):
            t.pack(changed)

    def test_aliases_and_secondary_fields(self):
        weapons,others=t.sources(self.rom)
        self.assertEqual(len(others),150)
        self.assertEqual(len(weapons),14)
        self.assertEqual(sum(map(len,weapons.values())),15)
        self.assertEqual([w["skill"] for w in weapons[46]],[85,92])
        self.assertEqual(weapons[52][0]["text"],"Alarm")
        self.assertEqual(weapons[36][0]["text"],weapons[13][0]["text"])
        self.assertNotEqual(weapons[36][0]["skill"],weapons[13][0]["skill"])

    def test_pixels_and_image_guard(self):
        pic=Image.new("RGB",(208,32),"white")
        pic.putpixel((3,2),(8,8,8))
        pic.putpixel((4,3),(8,8,132))
        self.assertEqual(t.pixels(pic,0,0,208),{(3,2),(4,3)})
        with self.assertRaises(ValueError):
            t.build(self.rom)
        self.assertLessEqual(len(t.name_entry.assemble("item_help_fast")),0x70)
        self.assertLessEqual(len(t.name_entry.assemble("item_help_trial")),0x90)
