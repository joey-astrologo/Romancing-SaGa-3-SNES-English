"""Ten-pixel Inventory attributes, native warnings and transfer timing."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import ash_digits as trial


def native(n,palette=0x2000):
    a=palette+2+(n//10)*4 if n>=10 else palette
    b=palette+2+(n%10)*4
    return struct.pack('<4H',a,b,a+2 if n>=10 else a,b+2)


class Numbers(unittest.TestCase):
    def test_all_slots(self):
        for n in range(100):
            for p in (0x2000,0x2400,0x2800):
                cell=native(n,p)
                self.assertEqual(trial._attribute(cell),(str(n),p))
                left,right,a,b=struct.unpack('<4H',trial.mapped(cell))
                self.assertEqual(left,p+4*(n//10)+0x250 if n>=10 else p)
                self.assertEqual(right,p+0x278+4*(n%10))
                self.assertEqual(a,left+2 if n>=10 else p)
                self.assertEqual(b,right+2)

    def test_bad_inputs(self):
        for bad in (bytes(8),native(100),native(10,0x3000),native(7)[:-1]+b'\x24'):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                trial.mapped(bad)

    def test_refresh_is_required(self):
        with TemporaryDirectory() as path:
            d=Path(path)
            valid=''.join(f'{t} 225 498 128\n{t} 258 1082 15\n' for t in range(9087,9690))
            for i,lines in enumerate((valid,valid.replace('258 1082','1 1082',1),valid[:-16])):
                (d/'beam.tsv').write_text(lines)
                if i==0:
                    self.assertEqual(trial._beam(d),(258,1082))
                else:
                    with self.assertRaises(ValueError):
                        trial._beam(d)


@unittest.skipUnless(trial.joined.CART.exists(),'Needs local Ash image')
class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=trial.joined.CART.read_bytes()
        cls.cart=trial.apply(cls.base)

    def test_image(self):
        self.assertEqual(trial.r.sha(self.cart),trial.SHA)
        self.assertEqual(self.cart[0x50000:0x5777c],self.base[0x50000:0x5777c])
        for pc in (0x5777c,0x5df694,0x5db79f,0x5dfa00):
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.assertRaises(ValueError):
                trial.apply(bad)

    def test_all_tiles(self):
        atlas=self.cart[0x5db6c0:0x5dbb80]
        self.assertEqual(len(atlas),19*64)
        for n in range(100):
            cell=native(n)
            masks=struct.unpack('<4H',trial.mapped(cell))
            pts={}
            for col,tile in enumerate(masks[:2]):
                if tile==0x2000:
                    continue
                start=(tile-0x2254)*16
                data=atlas[start:start+64]
                self.assertEqual(data[1::2],bytes(32))
                for x in range(16):
                    for y in range(16):
                        if data[16*(x//8)+32*(y//8)+2*(y%8)] & (128>>(x%8)):
                            for h in (0,1):
                                pts[x+16*col,y*2+h]=(8,8,8)
            self.assertEqual(pts,trial.pixels(self.base,cell))

    @unittest.skipUnless(all((trial.ROOT/'pairs'/m/k/'image.sha256').exists()
                             for m in trial.target.CASES for k in ('base','trial')),'Needs paired captures')
    def test_recordings(self):
        rows=trial.verify(trial.ROOT/'pairs',self.cart)
        self.assertEqual(sum(v['states'] for v in rows.values()),10564)
        self.assertEqual(sum(v['actors'] for v in rows.values()),316)
        self.assertEqual(sum(v['panels'] for v in rows.values()),36)
        self.assertEqual(sum(v['stages'] for v in rows.values()),298)
        self.assertEqual(sum(v['refresh'] for v in rows.values()),80)
        self.assertTrue(all(v['latest'][0]==v['latest'][1] for v in rows.values()))
