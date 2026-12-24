"""Elm hardware trial, live-name joins and observer safeguards."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image,ImageChops
from tools import elm_preview as elm,help_use,juniper_names as names,regression as r

ROOT=r.WORK/"elm-tests"


class ElmPreview(unittest.TestCase):
    def test_routes_have_separate_controls(self):
        self.assertEqual(len(list(elm.boot_cases())),12)
        self.assertEqual(set(elm.EXTRAS),set(elm.juniper_items.CASES)-{"passages859","fifth","sixth"})
        self.assertEqual(elm.VERSIONS,("juniper","elm"))
        self.assertTrue(names.english_keyboard(elm.SHA))
        self.assertFalse(names.english_keyboard(names.ALIGNED))
        self.assertFalse(names.supported("0"*64))
        for hero,text in names.ALIGNED_CASES:
            old,confirm=names.keys(hero,text)
            new,end=names.keys(hero,text,creation_delete=True)
            self.assertEqual(confirm,end)
            self.assertNotEqual(old,new)

    def test_start_and_stop_in_forest(self):
        self.assertEqual(names.walk_pauses(elm.SHA,"julian","JulianA"),(217,520,8))
        self.assertEqual(names.walk_pauses(elm.SHA,"monika","Luna"),(397,976,48))
        self.assertEqual(names.walk_pauses(names.ALIGNED,"monika","Luna"),(0,520,8))
        self.assertEqual(names.walk_pauses(elm.SHA,"monika","WWWWWWWW"),(0,0,0))

    def test_no_partial_file(self):
        with TemporaryDirectory() as temp:
            dest=Path(temp)/"test.sfc"
            with self.assertRaises(ValueError):
                elm.stage(b"bad",dest)
            self.assertFalse(dest.exists())


@unittest.skipUnless((ROOT/"trial.sfc").exists(),"Local Elm recordings required")
class ElmRecordings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=(ROOT/"control.sfc").read_bytes()
        cls.image=(ROOT/"trial.sfc").read_bytes()
        if r.sha(cls.image)!=elm.SHA or r.sha(cls.base)!=elm.elm_build.SHA:
            raise ValueError("Unexpected Elm recordings")

    def test_rom_keeps_both_headers_and_name_data(self):
        self.assertEqual(len(self.image),8388608)
        total=sum(self.image)&65535
        for p in (0xffdc,0x40ffdc):
            self.assertEqual(self.image[p:p+4],(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little"))
        self.assertEqual(self.base[0x450000:0x456000],self.image[0x450000:0x456000])
        self.assertEqual(self.base[0x420000:0x430000],self.image[0x420000:0x430000])

    def test_private_trial_preserves_existing_files(self):
        with TemporaryDirectory() as temp:
            dest=Path(temp)/"test.sfc"
            dest.write_bytes(b"keep")
            with self.assertRaises(ValueError):
                elm.stage(self.image,dest)
            self.assertEqual(dest.read_bytes(),b"keep")

    def test_forest_and_supplies(self):
        result=elm.check_forest(ROOT,self.base,self.image)
        self.assertEqual([result[k]["inventory"]["grants"] for k in ("julian","khalid")],[16,6])
        self.assertEqual(sum(v["frames"] for v in result.values()),50600)

    def test_boot_controls(self):
        boots=elm.check_boot(ROOT,self.image,r.WORK/"juniper2/matrix")
        self.assertEqual(sum(boots.values()),36)

    def test_name_width_and_punctuation(self):
        records=elm.check_live(ROOT,self.image)
        self.assertEqual([(v["name"],v["lookups"]) for v in records],
                         [("JulianA",23),("Luna",23),("WWWWWWWW",23)])

    def test_pointer_only_accepts_known_pixels(self):
        folder=ROOT/"use/reorder-spells"
        a,b=[Image.open(folder/side/"13870.png").convert("RGB") for side in ("control","trial")]
        for which in (a,b):
            changed=which.copy()
            changed.putpixel((1,110),(1,2,3))
            diff=ImageChops.difference(which,changed)
            with self.assertRaises(ValueError):
                help_use.blink("reorder-spells",diff,which,changed)
