"""Clock, legacy compatibility, and three-core controls for Sycamore."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from tools import sycamore_saves as s, sycamore


class MatrixShape(unittest.TestCase):
    def test_writers_and_readers(self):
        rows=list(s.slots.matrix(s.elm.VERSIONS))
        self.assertEqual(len(rows),36)
        writers={key for key,_,_,source in rows if not source}
        self.assertEqual(len(writers),9)
        for _,_,_,source in rows:
            if source:
                self.assertIn(source,writers)

    def test_input_guard(self):
        with self.assertRaisesRegex(ValueError,'Unexpected Sycamore save inputs'):
            s.verify(s.ROOT,(None,b''),(b'',b''),b'')


@unittest.skipUnless((s.clock.ROOT/'B/slots/all.png').exists(),'Requires the approved B controls')
class Captures(unittest.TestCase):
    def test_control_manifest(self):
        refs=s.approved()
        self.assertEqual(len(refs),27)
        self.assertEqual(len({p for p in refs.values()}),27)

    @unittest.skipUnless((s.SOURCE/'safety/names/load/load.png').exists(),'Requires ABC files')
    def test_stray_pixel(self):
        # A changed background within the name area must fail as well.
        ref=s.approved()['snes9x','load']
        abc=s.SOURCE/'safety/names/load/load.png'
        fields=s.slots.name_fields('load')
        s._renamed(abc,ref,fields)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'load.png'
            with Image.open(abc) as frame:
                changed=frame.convert('RGB')
            changed.putpixel((220,94),(119,110,100))
            changed.save(path)
            with self.assertRaisesRegex(ValueError,'Changed clock or adjacent'):
                s._renamed(path,ref,fields)

    @unittest.skipUnless((s.ROOT/'wide/10205.png').exists(),'Requires the dense B recording')
    def test_proven_animation(self):
        src=s.clock.ROOT/'B/wide'
        for key,sha in (('first',sycamore.SHA),('fixed',sycamore.FIX),('guard',sycamore.PUNCT)):
            folder=sycamore.ROOT/key/'B/wide'
            if not (folder/'image.sha256').exists():
                continue
            report=s.verify_phases(src,folder,candidate=sha)
            self.assertEqual(sorted(sum(report.values(),[])),list(range(7950,10201,30)))
        if (s.ROOT/'repeat/wide/10205.png').exists() and (sycamore.ROOT/'guard/B/wide/image.sha256').exists():
            report=s.verify_phases(src,sycamore.ROOT/'guard/B/wide',candidate=sycamore.PUNCT,
                                   frames=s.ROOT/'repeat/wide')
            self.assertEqual(report['separate'],[])

    @unittest.skipUnless((s.ROOT/'wide/10205.png').exists(),'Requires the dense B recording')
    def test_fake_pose(self):
        old=s.clock.ROOT/'B/wide/9510.png'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'9510.png'
            for point in ((65,95),(407,94),(424,94)):
                with Image.open(old) as shot:
                    image=shot.convert('RGB')
                image.putpixel(point,(11,22,33))
                image.save(path)
                with self.assertRaises(ValueError):
                    s._phase(old,path,s.ROOT/'wide',9510)

    @unittest.skipUnless((s.SOURCE/'safety/saves/file-3/core.json').exists(),'Requires the save matrix')
    def test_completed_matrices(self):
        commands=s.elm.command_preview.builds()[1][1]
        jp=s.r.rom_bytes()
        previous=(jp,(s.r.WORK/'juniper2/test.sfc').read_bytes())
        for name,candidate in (('first',sycamore.SHA),('fixed',sycamore.FIX),('guard',sycamore.PUNCT)):
            root=sycamore.ROOT/name
            if not (root/'safety/legacy/load/core.json').exists():
                continue
            trial=(jp,(root/'test.sfc').read_bytes())
            self.assertEqual(s.verify(root/'safety',previous,trial,commands,candidate=candidate),
                             dict(writes=9,reloads=27,screens=171,overwrite_pairs=1,three_file_restarts=6))


if __name__=='__main__':
    unittest.main()
