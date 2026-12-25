import json
import unittest
from tools import cumin_extended as extended


class CuminExtended(unittest.TestCase):
    def test_full_matrix(self):
        data=extended.verify()
        self.assertEqual(data,json.loads((extended.root/'extended.json').read_text()))
        saves=data['boot']['saves']
        self.assertEqual((saves['writes'],saves['reloads'],saves['screens']),(9,27,171))
        self.assertEqual(len(data['boot']['boot']),12)
        self.assertEqual(data['boot']['player']['imports'],6)
        self.assertEqual(data['batteries']['imports'],24)
        self.assertEqual(data['batteries']['restarts'],3)
        self.assertEqual(data['routing'],[dict(slots=3072,bank53=6064,bank55=391,samples=229379)]*2)
        self.assertEqual(sum(x['same']for x in data['exits'].values()),286)
        self.assertEqual(data['spells']['summary']['distinct'],42)
        self.assertEqual(data['spells']['summary']['writes'],125830)
        self.assertEqual(data['spells']['sunshine'],dict(writes=36,max_clocks=24))
        self.assertEqual(sum(len(v)for v in data['spells']['clocks'].values()),12)
