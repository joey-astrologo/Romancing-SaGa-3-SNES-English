"""Retain original battery verification with a precise Equipment comparison."""
import unittest
from unittest.mock import patch
from tools import saffron_imports as s

ROOT=s.p.r.WORK/'saffron/timed/A'
SHA='20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af'


@unittest.skipUnless((ROOT/'batteries/bsnes2014_accuracy/restart/status.png').exists() and
                     (s.p.ROOT/'aliases/bsnes/7/status.png').exists(),'Private cross-core alias recordings')
class ImportedEquipment(unittest.TestCase):
    def test_all_aliases(self):
        result=s.verify(ROOT,SHA)
        self.assertEqual((result['writes'],result['imports'],result['restarts']),(3,24,3))
        self.assertEqual({k:v['name']for k,v in result['cores'].items()},
                         {'snes9x':'Souffle','bsnes':'Candy','bsnes2014_accuracy':'Tarte'})

    def test_old_check_remains_strict(self):
        self.assertEqual(s.redwood.batteries()['imports'],24)
        with self.assertRaisesRegex(ValueError,'Changed imported status'):
            s.redwood.batteries(ROOT,candidate=SHA)
        with self.assertRaisesRegex(ValueError,'Changed imported status'):
            s.redwood.batteries(ROOT,candidate=SHA,status_check=lambda *a:False)

    def test_every_rgb_channel_checked(self):
        picture=s.p.picture
        for lib in s.p.CORES:
            old=s.p.ROOT/'aliases'/lib/'0'
            path=ROOT/'batteries'/lib/'0'
            expected=s.reference(old,0,lib)
            control=picture(old,'status')
            total=sum(a!=b for a,b in zip(control.getdata(),expected.getdata()))
            self.assertEqual(total,124 if lib=='bsnes' else 91)
            for xy in [(0,0),(149,178),(153,196),(370,170),(378,173),(118,27)]:
                with self.subTest(core=lib,point=xy):
                    wrong=expected.copy()
                    red,green,blue=wrong.getpixel(xy)
                    wrong.putpixel(xy,(red,green,blue^1))
                    def tamper(folder,screen):
                        return wrong if folder==path else picture(folder,screen)
                    with patch.object(s.p,'picture',tamper),self.assertRaisesRegex(ValueError,'Wrong Equipment pixels'):
                        s.status(old,path,0,lib)

    def test_alias_must_match_saved_identity(self):
        with self.assertRaisesRegex(ValueError,'Wrong alias source'):
            s.reference(s.p.ROOT/'aliases/snes9x/1',0,'snes9x')
