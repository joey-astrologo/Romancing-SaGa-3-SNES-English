"""Inventory attributes alongside Yew's battle item and spell changes."""
from pathlib import Path
import tempfile
import unittest

from tools import ash_digits as digits, yew

CONTROL='f92f093d7fb529e07f6377b1b992ba7386f162e75e090db8364c03dcefd3e8a8'
CANDIDATE='f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c'
ROOT=yew.ROOT/'digits'
PAIRS=ROOT/'pairs'
IMAGE=yew.ROOT/'trial'/'test.sfc'


@unittest.skipUnless(IMAGE.exists(),'Needs local Yew cartridge')
class YewDigits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=IMAGE.read_bytes()

    def test_isolation(self):
        base,image,_=yew.images()
        self.assertEqual(digits.r.sha(base),CONTROL)
        self.assertEqual(digits.r.sha(image),CANDIDATE)
        self.assertEqual(image,self.image)
        # Reverse only the reviewed attributes and the two header checksums.
        ash=digits.joined.CART.read_bytes()
        restored=bytearray(self.image)
        for pc,data in digits.edits(ash):
            end=pc+len(data)
            self.assertEqual(self.image[pc:end],data)
            self.assertEqual(base[pc:end],ash[pc:end])
            restored[pc:end]=ash[pc:end]
        self.assertEqual(digits.target.pine.join.banner.checksum(restored),base)

    @unittest.skipUnless((PAIRS/'group/trial/image.sha256').exists(),'Needs Yew captures')
    def test_inventory(self):
        reports=digits.verify(PAIRS,self.image,control=CONTROL,candidate=CANDIDATE)
        self.assertEqual(set(reports),set(digits.target.CASES))
        for key,count in [('actors',316),('states',10564),('panels',36),('stages',298),('refresh',80)]:
            self.assertEqual(sum(report[key] for report in reports.values()),count)
        for name,report in reports.items():
            self.assertEqual(report['latest'],[(258,1082 if name=='group' else 1076)]*2)
        self.assertEqual(reports['group']['changes'],[9491,9589])
        self.assertEqual(reports['switch']['changes'],[9095,9435])

    @unittest.skipUnless((PAIRS/'switch/trial/image.sha256').exists(),'Needs the switch pair')
    def test_illustrated_examples(self):
        # Direct VRAM reads independent of the formatter and palette helpers.
        # Top and bottom tile numbers on both sides of the gallery.
        cells=[('normal',9150,0,'06201e2008202020','5422942256229622'),
               ('switch',9450,0,'0a2002200c200420','582278225a227a22'),
               ('switch',9450,6,'00281a2800281c28','0028902a0028922a')]
        for mode,frame,row,old,new in cells:
            i=(frame-9087)*56+row*8
            for key,expected in [('base',old),('trial',new)]:
                data=(PAIRS/mode/key/'values.bin').read_bytes()
                self.assertEqual(data[i:i+8].hex(),expected)

    @unittest.skipUnless((PAIRS/'normal/trial/image.sha256').exists(),'Needs a Yew pair')
    def test_bad_frame(self):
        base=PAIRS/'normal/base'
        trial=PAIRS/'normal/trial'
        data=bytearray((trial/'values.bin').read_bytes())
        data[56*(9150-9087)]^=1
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/'values.bin').write_bytes(data)
            with self.assertRaisesRegex(ValueError,'9150'):
                digits._values(base,Path(tmp))

    @unittest.skipUnless((ROOT/'index.html').exists(),'Needs gallery')
    def test_gallery(self):
        import re
        html=(ROOT/'index.html').read_text()
        self.assertIn(CONTROL[:8],html)
        self.assertIn(CANDIDATE[:8],html)
        self.assertEqual(html.count('<figcaption>Yew · 10 px ·'),5)
        images=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(images),10)
        for src in images:
            self.assertTrue((ROOT/src).is_file())
