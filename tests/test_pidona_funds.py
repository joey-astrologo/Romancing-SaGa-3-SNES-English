"""Eight exact tickets, eight refusals and the cold voyage."""
from unittest import TestCase
from tools import pidona_funds as f


class PortBoundaries(TestCase):
    def test_script_and_mirror(self):
        base=f.SOURCE.read_bytes()
        info=f.compile_event(base)
        image=f.build(base)
        self.assertEqual(f.r.sha(image),f.SHA)
        self.assertEqual(info['events'],{0x884:(0x531fd8,0x531fff)})
        self.assertEqual(info['script'][-2:],bytes([0x43,0]))
        self.assertEqual(len(info['marks']),8)
        self.assertEqual(f.port.p.x.markers(image),info['bits'])
        self.assertEqual(image[0x3c427f:0x3c428a],f.NATIVE)
        self.assertEqual(image[0x532000:0x532178],base[0x532000:0x532178])
        self.assertEqual(f.port.ferry.third.myules.catalpa.add_scene(base,base,f)[0],image)

    def test_wrong_parent_and_storage(self):
        base=bytearray(f.SOURCE.read_bytes())
        for address in (f.SLOT,f.MARK,f.START,0x3c427f):
            with self.subTest(address=address),self.assertRaisesRegex(ValueError,'Expected Pidona'):
                other=base.copy()
                other[address]^=1
                f.build(other)

    def test_exact_fare_and_one_less(self):
        results=f.verify()
        self.assertEqual(results['frames'],55960)
        self.assertEqual(results['routing'],dict(slots=3072,bank53=2496,bank55=391,samples=229379))
        for i,(name,amount) in enumerate(zip(f.port.DEST,f.port.FARES)):
            row=results['routes'][name]
            self.assertEqual(row['paid']['final'],0)
            self.assertEqual(row['short'],dict(frames=920,map='004',party=2,final=amount-1))
            self.assertEqual(row['paid']['party'],1 if i==0 else 2)
            self.assertEqual(row['paid']['map'],f.port.ROUTES[i][4])

    def test_wrong_port_and_wrong_route(self):
        path=f.MATRIX/'trial/1-0'
        with self.assertRaisesRegex(ValueError,'input'):
            f.read(path,f.SHA,2,0)
        with self.assertRaisesRegex(ValueError,'recording'):
            f.read(path,f.SHA,1,1)
