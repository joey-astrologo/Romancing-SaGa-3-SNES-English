import unittest
from tools import field_speakers, story_images


class FieldSpeakers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart = story_images.DAMSON.read()

    def test_scope(self):
        data = field_speakers.coverage(self.cart)
        self.assertEqual(data['speakers'], dict(candidates=334, marks=312, events={
            '43D':15, '494':33, '532':38, '85B':125, '85C':16, '8F9':85}))
        self.assertEqual(len(data['openings']), 8)
        self.assertEqual(sum(len(ids) for ids in data['quests'].values()), 64)

    def test_damaged_handler(self):
        cart = bytearray(self.cart)
        cart[0x536de6] ^= 1
        with self.assertRaisesRegex(ValueError, 'Changed speaker data at 536D80'):
            field_speakers.verify(cart)

    def test_changed_army_speech(self):
        cart = bytearray(self.cart)
        cart[0x533420] ^= 1
        with self.assertRaisesRegex(ValueError, 'Changed speaker data at 533400'):
            field_speakers.verify(cart)
