"""A damaged common source must still fail when both LP captures agree."""
import unittest

from tools import creation_stats, profile_guard as guard, regression as r, status_panel


class ProfileGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=r.WORK/"alder1"
        cls.image=(cls.folder/"test.sfc").read_bytes()

    def test_common_source(self):
        guard.sources(self.image)
        for p in (status_panel.DATA,status_panel.DATA+351,creation_stats.LAYOUT+19):
            data=bytearray(self.image)
            data[p]^=1
            with self.subTest(address=p),self.assertRaises(ValueError):
                guard.sources(data)

    def test_known_good_reference(self):
        directory=self.folder/"ages"
        self.assertEqual(guard.compare(directory,directory,self.image,self.image),
                         dict(frames=13,heroes=8,declined=True,wide=True))

    def test_bad_labels_even_when_animation_matches(self):
        old=status_panel.screenshot(self.folder/"ages/trial/Julian","profile")
        for x,y in [(272,65),(395,85),(425,43)]:
            altered=old.copy()
            altered.putpixel((x,y),tuple(v^1 for v in old.getpixel((x,y))))
            with self.subTest(x=x,y=y),self.assertRaisesRegex(ValueError,"confirmation panel"):
                guard.frame(old,altered,0,"profile")

    def test_wrong_actor(self):
        old=status_panel.screenshot(self.folder/"ages/trial/Julian","profile")
        other=status_panel.screenshot(self.folder/"ages/trial/Sarah","profile")
        with self.assertRaisesRegex(ValueError,"Unknown character pose"):
            guard.frame(old,other,0,"profile")
