"""Check the active high-resolution name tiles and timing without an emulator."""
import unittest

from tools import creation_fast as fast,shop_prompts


class CreationFast(unittest.TestCase):
    def test_press_and_empty(self):
        for name in ("Julian","Katarina"):
            seq=fast.stages(name)
            def text_at(t):
                return seq[fast.stage(seq,t)][1:]
            self.assertEqual(text_at(600),(name,""))
            for i,t in enumerate(fast.DELETES,1):
                self.assertEqual(text_at(t+1),(name[:-i],"A"))
            self.assertEqual(text_at(648),("","A"))
            self.assertEqual(text_at(649),("A","A"))
            self.assertEqual(text_at(653),("AA","A"))

    def test_default_tilemap_hides_original_kana(self):
        raw=bytearray(800)
        raw[768:]=bytes.fromhex("ce23d223d623da23fa23fa23fa23fa23d023d423d823dc23fc23fc23fc23fc23")
        raw[:256:2]=shop_prompts.cell_data("Katarina",4,0)
        raw[256:704]=bytes([255])*448
        fast.check_vram(raw,"Katarina","")
        for offset in (0,704,768,799):
            changed=raw.copy()
            changed[offset]^=1
            with self.assertRaises(ValueError):
                fast.check_vram(changed,"Katarina","")

    def test_preview_only(self):
        raw=bytearray(800)
        raw[768:]=bytes.fromhex("de23e223e623ea23ee23f223f623fa23e023e423e823ec23f023f423f823fc23")
        raw[256:768:2]=raw[257:768:2]=shop_prompts.cell_data("A",8,0)
        fast.check_vram(raw,"","A")
        raw[257:768:2]=bytes(256)
        with self.assertRaises(ValueError):
            fast.check_vram(raw,"","A")
