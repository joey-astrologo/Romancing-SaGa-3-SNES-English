"""Native row counts, exact wording, bounded transfers and exit-time checks."""
import struct
import unittest

from tools import item_help_rows as h


class ItemHelpRows(unittest.TestCase):
    def test_complete_inventory(self):
        items=h.row_data(h.r.rom_bytes())
        self.assertEqual(len(items),30)
        self.assertEqual({k for k,x in items.items() if x["en"]!="\n".join(x["lines"])},
                         {3,4,233,237,244,245})
        self.assertEqual(len(items[3]["lines"]),3)
        self.assertEqual(items[5]["lines"],items[7]["lines"])
        self.assertEqual(items[240]["lines"][-1],"Effective while in inventory.")

    def test_row_descriptors_and_bounds(self):
        items=h.base.records(h.r.rom_bytes())
        blob=h.pack(items)
        start=0x4400
        for slot,(_,ptr) in h.INDEX.items():
            lines=h.LINES[slot]
            size=2*len(lines)-1
            self.assertEqual(blob[ptr-0x4000:ptr-0x4000+size],b"P".join([b"Q"]*len(lines)))
            total=0
            for i,line in enumerate(lines):
                count,address=struct.unpack_from("<HH",blob,0x300+2*(ptr&255)+4*i)
                self.assertEqual(address,start)
                raw=blob[start-0x4000:start-0x4000+64*count]
                self.assertEqual(raw[1::2],bytes(32*count))
                self.assertEqual(raw[::2],h.base.shop_prompts.cell_data(line,count,0))
                start+=64*count
                total+=count
            self.assertLessEqual(total,28)
        self.assertEqual(start,0x5800)
        items[5]["en"]="Deals damage."
        with self.assertRaises(ValueError):
            h.pack(items)

    def test_guard_and_driver(self):
        with self.assertRaises(ValueError):
            h.build(h.r.rom_bytes())
        for script in ("item_help_exit.lua","item_help_menu.lua"):
            self.assertEqual((h.r.TEST/script).read_text().count("tick()"),1)
        self.assertEqual(len(h.HEIGHTS),5)
