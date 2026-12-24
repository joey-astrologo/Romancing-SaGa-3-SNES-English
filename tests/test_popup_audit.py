"""Offline sprite overlap and position checks for the Japanese battle popup."""
import unittest

from tools import battle, popup_audit as audit, regression


class PopupAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = regression.rom_bytes()
        tiles = {}
        for index in range(10,14):
            pos,_ = battle.locations(index)
            tiles[index] = battle.expand(rom[pos:pos+26])
        cls.patterns = audit.masks(tiles)

    def composite(self,name,origins):
        screen = {}
        for index,(left,top) in reversed(list(zip(battle.WORDS[name],origins))):
            screen.update({(x+left,y+top):value for (x,y),value in self.patterns[index].items()})
        return screen

    def test_all_moving_poses(self):
        for (name,frame),poses in audit.MOVING.items():
            for origins,order in poses:
                with self.subTest(name=name,frame=frame,origins=origins):
                    result = audit.check_frame(frame,self.composite(name,origins),self.patterns)
                    self.assertEqual(result[name]["front_back"],order)
                    self.assertEqual(tuple(result[name]["positions"].values()),origins)

    def test_motion_and_settled_frames_are_distinct(self):
        screen = self.composite("miss",[(228,160),(236,160)])
        self.assertIn("miss",audit.check_frame(12752,screen,self.patterns))
        for frame in (12728,12736,12768):
            with self.assertRaises(ValueError):
                audit.check_frame(frame,screen,self.patterns)
        screen[229,160] = 255
        with self.assertRaises(ValueError):
            audit.check_frame(12752,screen,self.patterns)

    def test_full_frame_search_and_ambiguity(self):
        first = self.composite("miss",[(5,9),(13,9)])
        result = audit.locate(first,self.patterns,battle.WORDS["miss"])
        self.assertEqual(result,(((5,9),(13,9)),()))
        first.update(self.composite("miss",[(100,10),(108,10)]))
        with self.assertRaisesRegex(ValueError,"Ambiguous"):
            audit.locate(first,self.patterns,battle.WORDS["miss"])

    def test_fully_hidden_tile_is_not_evidence(self):
        self.assertIsNone(audit.locate({(0,0):0},{1:{(0,0):0},2:{(0,0):255}},(1,2)))
