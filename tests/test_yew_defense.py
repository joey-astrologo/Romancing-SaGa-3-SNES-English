"""Map isolation, original armor math and shared panel evidence."""
import re
import unittest

from tools import yew_defense as trial


class NumberMaps(unittest.TestCase):
    def test_transient(self):
        v=bytearray(65536)
        for j in trial.FIELDS:
            v[j:j+4]=bytes.fromhex('06200e20')
            v[j+64:j+68]=bytes.fromhex('08201020')
        self.assertEqual(trial._video('julian',13445,v),v)
        a=trial._video('julian',13446,v)
        self.assertEqual(a[0x912a:0x912e],bytes.fromhex('06200e20'))
        self.assertEqual(a[0x933a:0x933e],bytes.fromhex('54228422'))
        b=trial._video('julian',13447,v)
        self.assertEqual(b[0x912a:0x912e],bytes.fromhex('54228422'))
        self.assertEqual(trial._video('normal',9150,v),v)

    def test_blank_and_outside(self):
        for i in (7,8):
            self.assertEqual(trial._remap(trial.EMPTY,i),trial.EMPTY)
        with self.assertRaises(ValueError):
            trial._remap(trial.EMPTY,2)
        for i,cell in enumerate(trial.OUTSIDE,2):
            with self.assertRaises(ValueError):
                trial._remap(cell,i)
            self.assertEqual(trial._remap(cell,i,limits=True),cell)


@unittest.skipUnless(trial.gear.ROM.exists(),'Needs private Yew image')
class Defense(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=trial.original()
        cls.image=trial.apply(cls.base)

    def test_guard(self):
        self.assertEqual(trial.r.sha(self.image),trial.SHA)
        spans=trial.edits(self.base)
        self.assertEqual([(p,len(d)) for p,d in spans],
                         [(0x5df756,3),(0x5df7ef,3),(0x5df8a7,3),(0x5df8bd,3),(0x5dfb80,15)])
        self.assertEqual(self.base[0x50000:0x60000],self.image[0x50000:0x60000])
        self.assertEqual(self.base[0x56772:0x56778],bytes.fromhex('9004a963853a'))
        self.assertEqual(self.base[0x56783:0x56789],bytes.fromhex('9004a963853b'))
        for pos,_ in spans:
            damaged=bytearray(self.base)
            damaged[pos]^=1
            with self.assertRaises(ValueError):
                trial.apply(damaged)

    @unittest.skipUnless((trial.ROOT/'switch/trial/image.sha256').exists(),'Needs paired replays')
    def test_replays(self):
        report=trial.verify(trial.ROOT,self.base,self.image)
        self.assertEqual(len(report),7)
        self.assertEqual(sum(v['states'] for v in report.values()),12481)
        self.assertEqual(sum(v['snapshots'] for v in report.values()),589)
        self.assertEqual(sum(v['panels'] for v in report.values()),33)
        self.assertEqual(sum(v.get('consecutive',0) for v in report.values()),1206)
        self.assertEqual(sum(v['brightness'] for v in report.values()),15106)

    @unittest.skipUnless((trial.ROOT/'index.html').exists(),'Needs local gallery')
    def test_scenes(self):
        html=(trial.ROOT/'index.html').read_text()
        photos=re.findall(r'<img src="([^"]+)"',html)
        self.assertEqual(len(photos),16)
        self.assertTrue(all((trial.ROOT/p).is_file() for p in photos))
