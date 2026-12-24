"""Rev 1 rooftop entrance and full-window visibility checks without Mesen."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import original_map as rooftop, regression as r


class Rooftop(unittest.TestCase):
    def test_both_callers_and_map(self):
        rom = r.rom_bytes()
        rooftop.check_route(rom)
        for pos in (0x380500+0x1BF*2,0x388FE1,0x388FE3,0x3C8B43,0x3C8B9C,0x3C8C05):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                bad = bytearray(rom)
                bad[pos] ^= 1
                rooftop.check_route(bad)

    def test_tile_plane_and_wait_frame(self):
        data = bytearray(2+108*18)
        data[:2] = (10507).to_bytes(2,"little")
        data[4:6] = bytes([0xA0,0xC0])
        data[-2:] = bytes([1,1])
        self.assertEqual(rooftop.white_pixels(data),{(0,0),(143,47)})
        data[0] += 1
        with self.assertRaises(ValueError):
            rooftop.white_pixels(data)
        with self.assertRaises(ValueError):
            rooftop.white_pixels(data[:-1])

    def test_missing_unexpected_and_clipped_pixels(self):
        ink = {(2,3),(5,4)}
        def draw(left,top):
            screen = bytearray(256*224)
            for x,y in ink:
                screen[(y+top)*256+x+left] = 1
            return screen
        for pos in ((48,111),(52,107)):
            self.assertEqual(rooftop.origin(draw(*pos),ink),pos)
        screen = draw(48,111)
        screen[114*256+50] = 0
        with self.assertRaises(ValueError):
            rooftop.origin(screen,ink)
        screen = draw(48,111)
        screen[114*256+49] = 1
        with self.assertRaises(ValueError):
            rooftop.origin(screen,ink)
        with self.assertRaises(ValueError):
            rooftop.origin(draw(113,111),ink)

    def test_exiting_window(self):
        ink = {(0,0),(5,1),(8,3)}
        screen = bytearray(256*224)
        for x,y in ink:
            if x>=4:
                screen[(163+y)*256+x-4] = 1
        self.assertEqual(rooftop.origin(screen,ink,moving=True),(-4,163))
        with self.assertRaises(ValueError):
            rooftop.origin(screen,ink)
        screen[164*256+1] = 0
        with self.assertRaises(ValueError):
            rooftop.origin(screen,ink,moving=True)

    def test_delayed_reveal_and_motion(self):
        ink = {(0,0),(39,3)}
        def screen(path):
            i = int(path.stem[4:])
            x = 72-2*i
            pixels = bytearray(256*224)
            for dx,dy in ink:
                if dx+x>=0 and (dx==0 or i>=reveal):
                    pixels[(159-x+dy)*256+x+dx] = 1
            return pixels
        with tempfile.TemporaryDirectory() as tmp, patch.object(rooftop.grant_check,"foreground",screen):
            folder = Path(tmp)
            for name in ("wait11","page3"):
                (folder/f"{name}.png").write_bytes(b"same frame")
            reveal = 3
            result = rooftop.check_motion(folder,ink,(50,109))
            self.assertEqual((result["first_full"],result["first_clipped"]),(10499,10533))
            reveal = 5
            with self.assertRaises(ValueError):
                rooftop.check_motion(folder,ink,(50,109))
