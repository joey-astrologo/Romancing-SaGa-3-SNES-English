"""Wind Dart lookup, corrupt historical row and paired screenshots."""
import unittest
from tools import wind_dart as w


class WindDart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=w.r.rom_bytes()

    def test_school_only_ids(self):
        w.check_school(self.rom)
        self.assertEqual(self.rom[0x5530e:0x55314],bytes(w.SCHOOLS))
        self.assertEqual([key for key in range(170,212) if w.lookup(self.rom,key) is None],
                         list(w.SCHOOLS))
        self.assertEqual(w.lookup(self.rom,171),(0x3e3879,8,5,3))
        self.assertEqual([w.lookup(self.rom,i)[3] for i in range(171,177)],[3,5,4,5,8,18])

    def test_false_match(self):
        data=bytearray(self.rom)
        self.assertEqual(data[0x3e38ff],255)
        data[0x3e38ff]=170
        self.assertEqual(w.lookup(data,170),(0x3e38ff,15,31,1))
        with self.assertRaisesRegex(ValueError,"Changed spell data"):
            w.check_school(data)

    def test_fixed_digit_and_table(self):
        self.assertEqual(self.rom[0x553b4:0x553bc],bytes.fromhex("a20600860e2036d8"))
        for address in (0x546ee,0x5530e,0x553b5,0x554f8,0x3e1859,0x3e39a4):
            data=bytearray(self.rom)
            data[address]^=1
            with self.subTest(pc=address),self.assertRaises(ValueError):
                w.check_school(data)

    def test_paired_captures(self):
        root=w.r.WORK/"wind-dart"
        if not (root/"rowan/cost.tsv").exists():
            self.skipTest("Run the separate Wind Dart recordings for this comparison")
        self.assertEqual(w.verify(root),dict(trace_rows=76,forced_cost=22,second_row_cost=0,
                                              school_cost=1,natural_squall_cost=1,trial=w.ROWAN))
        with self.assertRaisesRegex(ValueError,"icon or cost"):
            w.check_field(root/"rowan/170.png","school")
        with self.assertRaisesRegex(ValueError,"icon or cost"):
            w.check_field(root/"rowan/school.png","intermediate")
        data=bytearray((root/"rowan/initial.bin").read_bytes())
        data[63]=170
        with self.assertRaisesRegex(ValueError,"original Thomas"):
            w.records(data)
