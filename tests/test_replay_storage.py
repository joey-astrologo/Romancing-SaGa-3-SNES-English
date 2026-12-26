import sys
import tempfile
import unittest
from pathlib import Path
from tools import replay_storage as s


class ReplayStorage(unittest.TestCase):
    def test_captures(self):
        with tempfile.TemporaryDirectory()as temp:
            a,b=[Path(temp)/tag for tag in ('trial','reference')]
            for path in (a,b):
                path.mkdir()
                (path/'same.z').write_bytes(b'frame'*800000)
                (path/'different.z').write_text(path.name)
            (a/'new.z').write_text('fresh')
            ref=b/'same.z'
            self.assertTrue(s.equal(a/'same.z',ref))
            self.assertEqual(s.share(a,b),int(sys.platform=='darwin'))
            self.assertTrue(s.equal(a/'same.z',ref))
            self.assertFalse(ref.samefile(a/'same.z'))
            (a/'same.z').write_bytes(b'test')
            self.assertEqual(ref.read_bytes(),b'frame'*800000)
            self.assertEqual((a/'different.z').read_text(),'trial')
            self.assertEqual((a/'new.z').read_text(),'fresh')
