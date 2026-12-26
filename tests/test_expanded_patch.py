import tempfile
import unittest
from pathlib import Path

from tools import expanded_patch as patch, azalea_run as azalea


class ExpandedPatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = patch.r.rom_bytes()
        cls.image = (azalea.ROOT / 'test.sfc').read_bytes()
        cls.data = patch.encode(cls.source, cls.image, azalea.SHA)

    def test_expansion_is_complete(self):
        self.assertEqual(patch.apply(self.source, self.data), self.image)
        for fill in (0, 255):
            padded = self.source + bytes([fill]) * len(self.source)
            self.assertEqual(patch.latest.apply(padded, self.data), self.image)

    def test_wrong_source_header_or_checksum(self):
        with self.assertRaisesRegex(ValueError, 'Japanese Rev 1'):
            patch.apply(bytes(512) + self.source, self.data)
        for pos, message in ((0x40ffd5, 'headers'), (0x400000, 'checksum')):
            changed = bytearray(self.image)
            changed[pos] ^= 1
            with self.assertRaisesRegex(ValueError, message):
                patch.encode(self.source, changed, patch.r.sha(changed))

    def test_bad_ips(self):
        for body in (b'', b'ABC', b'EOF\0\1X', b'\x40\0\1\0\1X', b'\0\0\0\0\0',
                     b'\0\0\0\0\2X', self.data[5:-4]):
            with self.assertRaises(ValueError):
                patch.apply(self.source, b'PATCH' + body + b'EOF')

    def test_idempotence_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            save = Path(folder) / 'RS3-English-Azalea-ExHiROM.srm'
            save.write_bytes(b'private save')
            args = self.source, self.image, azalea.SHA, 'Azalea', folder
            rom, ips = patch.export(*args)
            self.assertEqual(patch.export(*args), (rom, ips))
            self.assertEqual(rom.read_bytes(), self.image)
            self.assertEqual(ips.read_bytes(), self.data)
            ips.write_bytes(b'other')
            with self.assertRaisesRegex(ValueError, 'Different existing file'):
                patch.export(*args)
            self.assertEqual(ips.read_bytes(), b'other')
            self.assertEqual(save.read_bytes(), b'private save')
