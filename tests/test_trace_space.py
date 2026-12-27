from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch
from tools import trace_space as t


@unittest.skipUnless(sys.platform=='darwin','macOS filesystem compression')
class TraceSpace(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(dir=t.WORK)
        self.addCleanup(temp.cleanup)
        self.dir=Path(temp.name)
        self.p=self.dir/'state.bin'
        self.data=bytes(range(64))*16384
        self.p.write_bytes(self.data)

    def test_verified_and_repeatable(self):
        old=self.p.stat()
        self.assertGreater(t.completed(self.dir),0)
        self.assertEqual(self.data,self.p.read_bytes())
        self.assertEqual(old.st_mtime_ns,self.p.stat().st_mtime_ns)
        self.assertEqual(t.completed(self.dir),0)

    def test_paths(self):
        link=self.dir/'link.tsv'
        link.symlink_to(self.p)
        os.link(self.p,self.dir/'copy.bin')
        for ext in ('sfc','ips','mss','z','srm','png','html'):
            (self.dir/('other.'+ext)).write_bytes(self.data)
        self.assertEqual(t.completed(self.dir),0)
        self.assertTrue(link.is_symlink())

    def test_bad_copy(self):
        old=self.p.stat().st_ino
        def corrupt(args,check):
            Path(args[-1]).write_bytes(b'broken')
        with patch.object(t.subprocess,'run',side_effect=corrupt),self.assertWarns(UserWarning):
            self.assertEqual(t.completed(self.dir),0)
        self.assertEqual(old,self.p.stat().st_ino)
        self.assertEqual(self.data,self.p.read_bytes())

    def test_independent_clone(self):
        from tools import replay_storage as replay
        for i in range(3):
            (self.dir/f'{i}.z').write_bytes(self.data if i<2 else self.data[::-1])
        self.assertEqual(replay.duplicates(self.dir,apply=True),1)
        a,b=self.dir/'0.z',self.dir/'1.z'
        self.assertFalse(a.samefile(b))
        a.write_bytes(b'edited')
        self.assertEqual(b.read_bytes(),self.data)
        self.assertEqual((self.dir/'2.z').read_bytes(),self.data[::-1])
