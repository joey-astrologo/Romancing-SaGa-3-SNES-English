"""Larch menu observations and earlier ten-pixel figure coverage."""
import tempfile
import unittest
from pathlib import Path

from tools import larch_menus as menus


class ObservationScope(unittest.TestCase):
    def test_trace_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'trace.tsv').write_bytes(b'1\tstart\n')
            stored=menus.observations(root)
            (root/'example.png').write_bytes(b'animation')
            self.assertEqual(menus.observations(root),stored)
            (root/'trace.tsv').write_bytes(b'2\tstart\n')
            self.assertNotEqual(menus.observations(root),stored)
            (root/'trace.tsv').write_bytes(b'1\tstart\n')
            for ext in ('bin','party','vram','stage','map','live'):
                with self.subTest(ext=ext):
                    path=root/('1.'+ext)
                    path.write_bytes(b'\0')
                    self.assertNotEqual(menus.observations(root),stored)
                    path.unlink()

    def test_coverage(self):
        self.assertEqual(set(menus.EXPECTED),set(menus.CASES))
        self.assertEqual(set(menus.CASES),{*menus.gear.MODES,menus.defense.LIMITS,*menus.defense.BAGS})
        self.assertEqual(set((*menus.ADDITIONAL,*menus.defense.BAGS)),set(menus.digits.target.CASES))


@unittest.skipUnless(menus.CART.exists(),'Needs local Larch cartridge')
class LarchMenus(unittest.TestCase):
    def test_build(self):
        image=menus.CART.read_bytes()
        self.assertEqual(menus.r.sha(image),menus.SHA)
        self.assertEqual(menus.larch.combined(menus.gear.ROM.read_bytes()),image)

    @unittest.skipUnless(all((menus.ROOT/m/'trial/trace.tsv').exists() for m in menus.CASES),
                         'Needs Larch defense recordings')
    def test_seven_routes(self):
        image=menus.CART.read_bytes()
        rows=[menus._matched(menus.ROOT,m,image) for m in menus.CASES]
        for name,total in [('states',12481),('snapshots',589),('panels',33),('consecutive',1206)]:
            self.assertEqual(sum(row.get(name,0) for row in rows),total)

    @unittest.skipUnless((menus.ROOT/'single/restore/trial/image.sha256').exists(),
                         'Needs supplemental Inventory recordings')
    def test_attributes(self):
        image=menus.CART.read_bytes()
        rows=[menus._inventory(menus.ROOT,m,image) for m in menus.digits.target.CASES]
        self.assertEqual(sum(row['primary'] for row in rows),2412)
        self.assertEqual(sum(row['party_rows'] for row in rows),18)
        self.assertEqual(sum(row['panels'] for row in rows),36)

    @unittest.skipUnless((menus.ROOT/'counts-control/image.sha256').exists(),'Needs Larch bag recordings')
    def test_counts(self):
        report=menus._counts_check(menus.ROOT/'counts',menus.CART.read_bytes())
        self.assertEqual(report,dict(pages=13,slots=104,states=3811))
