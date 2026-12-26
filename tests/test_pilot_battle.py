import unittest
from unittest.mock import patch

from tools import pilot_battle as p


class PilotBattle(unittest.TestCase):
    def test_isolated_image_rejected(self):
        with patch.object(p,'SOURCE',p.c.ROOT/'test.sfc'):
            with self.assertRaisesRegex(ValueError,'Wrong joined'):
                p.read()

    def test_cold_routes_and_battle_streams(self):
        data=p.verify()
        self.assertEqual(data['sha'],p.SHA)
        self.assertEqual(data['reference'],p.c.f.SHA)
        self.assertEqual((data['katarina'],data['khalid']),(30977,76480))
        self.assertEqual((data['paired_frames'],data['targets'],data['attackers']),(19586,34,12))
        for key,event in (('route','B59'),('khalid','B69')):
            rows=p.c.c.log(p.ROOT/key,'field.tsv')
            self.assertEqual(rows[-1][1],event)
            self.assertEqual(int(rows[-1][0])+1,data['katarina'if key=='route'else key])
