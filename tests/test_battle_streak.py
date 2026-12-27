import unittest
from tools import polyanthus as build


class Tournament(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=build.streak.trial()

    def test_new_reader(self):
        self.assertEqual(build.r.sha(self.cart),build.SHA)
        self.assertEqual(self.cart[0x2ce72:0x2ce76],bytes.fromhex('2211b9fe'))
        self.assertEqual(build.streak.labels(self.cart)[1],'You defeat 1!!!')
        self.assertEqual(build.streak.labels(self.cart)[10],'You defeat all foes!!!')

    def test_results(self):
        shifts=build.streak.verify(self.cart)
        self.assertEqual([list(shifts.values()).count(i) for i in (-1,0,1)],[2,11,5])

    def test_timer_exception(self):
        before=bytes(0x906)
        after=bytearray(before)
        after[0x80d]=after[0x904]=1
        build.streak.compare_state(before,after,1)
        after[0x903]=1
        with self.assertRaises(ValueError):
            build.streak.compare_state(before,after,1)

    def test_catalog(self):
        rows=build.inventory.directory(self.cart)
        self.assertEqual([row[0]for row in rows if row[2]==0],[46,47,48,49])
        self.assertEqual(rows[26][1:3],('FD:9AC7',5))
        self.assertEqual(rows[27][1:3],('FD:9ACC',8))
        for offset,fn in [(0x3d9800,build.inventory.directory),(0x2d0af,build.inventory.readers)]:
            bad=bytearray(self.cart)
            bad[offset]^=1
            with self.assertRaises(ValueError):
                fn(bytes(bad))

    def test_defend(self):
        self.assertEqual(build.inventory.battle_moves.combat(self.cart)['states'],10)
