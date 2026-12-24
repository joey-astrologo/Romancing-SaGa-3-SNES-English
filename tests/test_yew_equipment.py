"""Guard the local Equipment selector and its interaction with nearby menus."""
import unittest

from tools import yew_equipment as target


class EquipmentMap(unittest.TestCase):
    def test_ten_pixel_references(self):
        native=bytearray(0x700)
        for i in range(7):
            j=0x32a+i*128
            native[j:j+4]=bytes.fromhex('26282628')
            native[j+64:j+68]=bytes.fromhex('28282828')
        result=target._remap(bytes(0x9000)+native)
        for i in range(7):
            j=0x32a+i*128
            self.assertEqual(result[j:j+4],bytes.fromhex('742a9c2a'))
            self.assertEqual(result[j+64:j+68],bytes.fromhex('762a9e2a'))
        native[0x36a]^=2
        with self.assertRaisesRegex(ValueError,'lower'):
            target._remap(bytes(0x9000)+native)

    def test_samples(self):
        self.assertEqual(sum(len(target._frames(key)) for key in target.MODES),441)
        for mode,t in [('wide',7980),('julian',13440)]:
            frames=set(target._frames(mode))
            for i in range(7):
                self.assertTrue({t+90*i+d for d in (*range(17),60)}<=frames)


@unittest.skipUnless(target.ROM.exists(),'Requires local Yew image')
class EquipmentTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=target.ROM.read_bytes()
        cls.image=target.apply(cls.base)

    def test_local_hooks(self):
        self.assertEqual(target.r.sha(self.image),target.SHA)
        updates=target.edits(self.base)
        self.assertEqual([(pc,len(data)) for pc,data in updates],
                         [(0x53c04,5),(0x53c74,5),(0x5dfb00,122)])
        for start,end in ((0x52e45,0x52e80),(0x5768f,0x57891),(0x5db000,0x5dbc60),
                          (0x5df460,0x5dfb00),(0x5e0000,0x600000)):
            self.assertEqual(self.base[start:end],self.image[start:end])

    def test_guard(self):
        for pc in (0x53c04,0x53c74,0x5dfb00,0x5df980):
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                target.apply(bad)

    @unittest.skipUnless(all((target.ROOT/m/k/'beam.tsv').exists() for m in target.MODES
                             for k in ('base','trial')),'Requires paired Equipment captures')
    def test_paired_captures(self):
        data=target.verify(target.ROOT,self.base,self.image)
        self.assertEqual(sum(v['states'] for v in data.values()),6178)
        self.assertEqual(sum(v['frames'] for v in data.values()),441)
        self.assertEqual(sum(v['panels'] for v in data.values()),17)
        self.assertEqual(sum(v['adjacent'] for v in data.values()),10)
