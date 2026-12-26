import json
import unittest
from tools import cumin,teak_check as t


class Teak(unittest.TestCase):
    def test_menu(self):
        a=t.v.base.read()
        b=t.v.build(a)
        self.assertEqual(t.r.sha(b),t.SHA)
        self.assertEqual(t.verify(t.root/'local',a,b),dict(control=t.v.base.SHA,trial=t.SHA,rows=[187,73]))
        self.assertEqual(t.render(t.root/'local'),(t.root/'index.html').read_text())

    def test_source_guards(self):
        a=t.v.base.read()
        for pos in [t.v.FIRST,0x4c2d8,0x4c0e0,0x4c423]:
            with self.assertRaises(ValueError):
                t.v.build(a[:pos]+bytes([a[pos]^1])+a[pos+1:])
        with self.assertRaises(ValueError):
            t.v.build(bytes.fromhex('5c10116c')+a[4:])

    def test_exact_color(self):
        for i,width in enumerate((4,5,6)):
            im=t.expected(i)
            points=[x+t.BOX[0]for x in range(im.width)for y in range(im.height)if im.getpixel((x,y))==t.RED]
            start=(144,208,288)[i]
            self.assertEqual(min(points)-start,start+16*width-1-max(points))
            self.assertEqual(len(points),[408,700,774][i])
