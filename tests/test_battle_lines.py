import unittest
from tools import gladiolus as g


class BattleLines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=g.lines.trial()

    def test_event_directory(self):
        self.assertEqual(g.r.sha(self.cart),g.SHA)
        self.assertEqual(g.lines.audit(self.cart),1154)
        self.assertEqual(set(g.lines.sources(self.cart)),set(g.lines.CASES))

    def test_wrong_dynamic_operand(self):
        with self.assertRaises(ValueError):
            g.lines.program(self.cart,51,'How did I lose to\n{enemy}...')

    def test_corrupt_script(self):
        damaged=bytearray(self.cart)
        p=int.from_bytes(damaged[0x60b32a:0x60b32c],'little')
        damaged[0x600000+p]^=1
        with self.assertRaises(ValueError):
            g.lines.audit(bytes(damaged))

    def test_rendering(self):
        self.assertEqual(g.lines.verify(self.cart),dict(dialogue=20,edited=2,museparty=2,headers=13))

    def test_encounters(self):
        self.assertEqual(len(g.opening.verify(self.cart)),7)
        self.assertEqual(g.opening.defense(self.cart),2800)
