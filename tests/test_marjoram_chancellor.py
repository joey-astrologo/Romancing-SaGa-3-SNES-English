from unittest import TestCase
from tools import marjoram_chancellor as door


class Chancellor(TestCase):
    def test_four_records_and_five_stops(self):
        records=door.verify()
        self.assertEqual(tuple(records),door.LINES)
        self.assertEqual(records[62364]['start'],0x3b0881)
        self.assertEqual(records[62364]['end'],0x3b08a8)
        self.assertIn('*NPCname $06',records[62348]['english'])
        self.assertEqual(sum(v['english'].count('*pause') for v in records.values()),6)
        self.assertEqual(len(door.STOPS),5)

    def test_reject_changed_speaker(self):
        data=bytearray(door.f.read())
        data[0x3b0880]^=1
        with self.assertRaisesRegex(ValueError,'Changed chancellor'):
            door.passages(data)
