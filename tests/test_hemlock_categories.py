from unittest import TestCase
from tools import hemlock_categories as c


class SkillsAfterEquipment(TestCase):
    def test_refresh(self):
        base=c.source()
        trial=c.apply(base)
        self.assertEqual(c.r.sha(trial),c.SHA)
        with self.assertRaises(ValueError):
            c.apply(trial)
        self.assertEqual(trial[0x17f600:0x17fcc0],c.category.pack()[0])
        self.assertEqual(trial[0x5dfc92:0x5dfc9f],bytes.fromhex('c9c006 f004 5cb3fc5d 5c40a25d'))
        result=c.verify(c.ROOT,base,trial)
        for case,f in [('direct',1142),('equipment',1652)]:
            self.assertEqual(result[case]['extra'],(f,'5DA279','6800','D7F600','06C0'))
            self.assertEqual(result[case]['unblank'],[244,255])
        self.assertEqual(result['six']['frames'],1481)
