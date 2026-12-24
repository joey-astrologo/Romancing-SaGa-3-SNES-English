"""The 4C0 room must reach the original FF without reading a Skills mask."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import menu_watch as watch


class MenuWatch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.live = self.root/"matrix/passages4C0"
        self.probe = self.root/"watch4C0"
        for folder in (self.live,self.probe):
            folder.mkdir(parents=True)
            for name in ("trace.tsv","windows.tsv","calls.tsv","page9.bin"):
                (folder/name).write_bytes(b"sample")
        self.image = b"\xff"*0x400000
        (self.probe/"sha256.txt").write_text(watch.r.sha(self.image))
        (self.probe/"ranges.tsv").write_text("2FDCB5 2FDE25\n3CF279 3CF400\n")
        patches = patch.object(watch,"ranges",return_value=[(0x2fdcb5,0x2fde25),watch.storage.ROOM_4C0])
        patches.start()
        self.addCleanup(patches.stop)

    def check_hits(self,hits):
        (self.probe/"access.tsv").write_text(hits)
        return watch.verify(self.root,self.image,self.image)

    def test_only_positive_control(self):
        good = "9385 FCF279\n"
        self.assertEqual(self.check_hits(good),dict(protected=391,accesses=1,distinct=1,menu_regions=1))
        for bad in ("",good*2,"9384 FCF279\n",good+"9386 FCF27A\n",good+"9399 EFDCB5\n"):
            with self.subTest(bad=bad),self.assertRaisesRegex(ValueError,"room read"):
                self.check_hits(bad)

    def test_dropped_range_and_changed_replay(self):
        good = "9385 FCF279\n"
        (self.live/"page9.bin").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"page9"):
            self.check_hits(good)
        (self.probe/"ranges.tsv").write_text("3CF279 3CF400\n")
        with self.assertRaisesRegex(ValueError,"watched allocations"):
            self.check_hits(good)

    def test_startup_reads_are_required_and_protected(self):
        regions = [*watch.storage.STARTUP,watch.storage.ROOM_4C0]
        (self.probe/"ranges.tsv").write_text("".join(f"{a:06X} {b:06X}\n" for a,b in regions))
        rows = [(30,0xc666c0,61),(31,0xc666fd,498),(771,0xfdf060,32),(9385,0xfcf279,1)]
        good = "".join(f"{f} {p+i:06X}\n" for f,p,n in rows for i in range(n))
        log = self.probe/"access.tsv"
        log.write_text(good)
        self.assertEqual(watch.verify(self.root,self.image,self.image,regions=regions)["accesses"],592)
        for wrong in (good[10:],good.replace("31 C666FD","30 C666FD"),good+"9386 FCF279\n"):
            log.write_text(wrong)
            with self.assertRaisesRegex(ValueError,"room read"):
                watch.verify(self.root,self.image,self.image,regions=regions)
        log.write_text(good)
        for start,end in watch.storage.STARTUP:
            changed = self.image[:end-1]+b"\0"+self.image[end:]
            (self.probe/"sha256.txt").write_text(watch.r.sha(changed))
            with self.assertRaisesRegex(ValueError,"startup data"):
                watch.verify(self.root,self.image,changed,regions=regions)
