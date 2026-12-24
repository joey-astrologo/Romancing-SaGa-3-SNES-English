"""Pin the combined build, both controls, script boundaries and the opening trace."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import brook_build, brook_preview, brook_storage, compatibility, latest
from tools import regression as r, relay_build, storage, vale_build


class BrookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = vale_build.build()
        cls.trial = brook_build.build(cls.parent)

    def test_combined(self):
        rom,image,report,_,events,markers = self.trial
        self.assertEqual(r.sha(image),"5ed604ec14a02613131edd0c43db96e622522acb6d91c7b19f13bade1409e2c9")
        self.assertEqual(len(image),4194304)
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["brook_parent"],brook_storage.VALE)
        self.assertEqual((report["passages"],report["brook_clause"],len(events),len(markers)),
                         (111,60876,52,1423))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3534,largest=1536,spans=7,directory_slots=21,before_camp=614))
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(rom[a:b],image[a:b])

    def test_graphics_space_and_controls(self):
        safe = brook_storage.candidates(self.parent)
        self.assertEqual((len(safe),sum(b-a for a,b in safe)),(24,21207))
        for gap,length in self.parent[2]["script_gaps"]:
            start = int(gap,16)
            self.assertFalse(any(a<start+length and b>start for a,b in safe))
        for module in brook_build.MODULES:
            control = brook_build.control(self.parent,self.trial,module)
            self.assertNotEqual(control,self.trial[1])
            for p,blob in module.edits(control):
                self.assertEqual(control[p:p+len(blob)],self.parent[1][p:p+len(blob)])
                self.assertEqual(self.trial[1][p:p+len(blob)],blob)
                if p>=0x100000:
                    self.assertTrue(any(a<=p and p+len(blob)<=b for a,b in safe),hex(p))

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = (Path(tmp)/brook_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"save")
            brook_preview.publish(self.trial)
            patch_data = (Path(tmp)/brook_preview.IPS).read_bytes()
            self.assertEqual(r.sha(patch_data),"9af88dad202cde0e49dc13952e28e8aca1d4822869e2376a5b8e34e4e4d8a258")
            self.assertEqual(latest.apply(self.trial[0],patch_data),self.trial[1])
            self.assertEqual(save.read_bytes(),b"save")

    def test_news_timing_and_names(self):
        steps = []
        for line in (r.TEST/"brook-news.tsv").read_text().splitlines():
            frame,pc,code,*rest = line.split()
            steps.append((int(frame),int(pc,16),int(code,16),*rest))
        validate = compatibility.coup_news
        seen = self.trial[5]
        draws = validate(steps,seen)
        self.assertEqual(len(draws),31)
        for frame in (6094,6096,6109,6117,6135,6152,6213,6221,6242):
            bad = [(f+int(f==frame),*row) for f,*row in steps]
            with self.subTest(frame=frame),self.assertRaises(ValueError):
                validate(bad,seen)
        with self.assertRaises(ValueError):
            validate(steps,seen-{0xed6366})
        with self.assertRaises(ValueError):
            validate(steps[::-1],seen)
