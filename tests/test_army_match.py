import unittest
from tools import arnica as a


class Matchup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=a.base.read()
        cls.cart=a.match.trial()

    def test_directory(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        self.assertEqual(self.parent[0x3dc000:0x3dd929],self.cart[0x3dc000:0x3dd929])
        ids=a.match.opponents(self.cart)
        self.assertEqual((len(ids),len(set(ids))),(30,29))
        self.assertEqual(ids[:4],[49,48,51,50])

    def test_names(self):
        rows=a.match.names(self.cart)
        self.assertEqual([rows[i][0]for i in (4,5,48,49,57,77,255)],
                         ['Khalid','Mikhail','Godwin','Goblin King','Crux','Clarks','Leaderless'])
        self.assertTrue({53,54,55,62,65,66,67,68,69,77,78}<=set(rows))
        self.assertFalse(set(range(8,48))&set(rows))

    def test_changed_opponent(self):
        data=bytearray(self.parent)
        data[0x2fc075]^=1
        with self.assertRaises(ValueError):
            a.match.opponents(data)

    def test_changed_name(self):
        data=bytearray(self.parent)
        data[0x3d1600]^=1
        with self.assertRaises(ValueError):
            a.match.names(data)

    def test_playback(self):
        proof=a.verify(self.cart)
        self.assertEqual((proof['names'],proof['amounts'],proof['matchups']),(57,100,74))
        self.assertEqual(sum(proof['samples'].values()),8907)
        self.assertEqual(proof['inherited'],[2551,10910])
