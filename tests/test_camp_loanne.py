"""Keep the live place lookup, original dispatch schedule and adjacent scripts."""
from copy import deepcopy
import unittest

from tools import batch, camp_loanne as loanne, latest, multibank as mb, player_names
from tools import regression as r, return_check, windows


class CampLoanne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = player_names.build()
        cls.saved = deepcopy(cls.parent[2:])
        cls.trial = loanne.build(cls.parent)

    def test_cartridge_and_parent(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.saved,self.parent[2:])
        self.assertEqual(report["loanne_parent"],r.sha(self.parent[1]))
        self.assertEqual(r.sha(image),"e0bc7af74cb12ce7acc06c9f1acc84a47abb503c0a78e742407e06716d94f32c")
        self.assertEqual((len(rows),len(bits),report["passages"]),(52,1198,101))
        self.assertEqual(report["used"],[8037,8179,8011])
        self.assertEqual(report["by_bank"],{"E1":430,"ED":421,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(image[loanne.HOOK:loanne.HOOK+2],bytes.fromhex("d0dd"))
        self.assertEqual(image[loanne.STUB:loanne.STUB+4],bytes.fromhex("5c005ee1"))
        self.assertEqual(image[loanne.HOOK-7:loanne.HOOK],self.parent[1][loanne.HOOK-7:loanne.HOOK])

    def test_layout_and_dispatches(self):
        rom,image,report,events,rows,bits = self.trial
        body = bytes.fromhex(events["852"]["place"]["body"])
        self.assertEqual([batch.width(x) for x in loanne.LINES],[224,69,131])
        self.assertEqual(body[:2],bytes.fromhex("3b08"))
        self.assertEqual(image[loanne.FIRST-2:loanne.FIRST+len(body)+4],
                         bytes.fromhex("4f40")+body+bytes.fromhex("2c4f0d2a"))
        offsets = list(return_check.dispatches(body[2:]))
        self.assertEqual(len(offsets),len(windows.decode(rom,0x3C282E,0x3C284A)))
        self.assertEqual([i for i,k in enumerate(offsets) if body[2+k]==0x24],[15])
        draws = {mb.BUS+loanne.FIRST+3+k for k in offsets if body[2+k]!=0x24}
        self.assertEqual(len(draws),24)
        self.assertEqual(draws,{p for p in bits if 0xED69F6<p<0xED6A6C})
        self.assertEqual(image[mb.BITMAP:mb.TABLE],mb.bitmap(bits))

    def test_move_8f2_and_neighbors(self):
        old_rows = {n:(a,b) for n,a,b in self.parent[4]}
        old = self.parent[1]
        _,image,report,_,rows,_ = self.trial
        self.assertEqual(len(report["loanne_shifted"]),15)
        for n,start,end in rows:
            a,b = old_rows[n]
            if n==0x852:
                self.assertEqual(image[start:loanne.FIRST],old[a:loanne.FIRST])
                self.assertEqual(image[loanne.STOP+88:end],old[loanne.STOP:b])
            else:
                self.assertEqual(image[start:end],old[a:b])
                if n==0x8F2:
                    self.assertEqual((start,end),(0x217F23,0x217F65))
                else:
                    self.assertEqual(start-a,88 if 0x2D6A3A<=a<0x2D7F9B else 0)

    def test_exact_positions(self):
        positions = loanne.relocated(self.parent,self.trial)
        self.assertEqual(positions["ED69F6","6A3A"],("ED69F6","6A92"))
        self.assertEqual(positions["ED69F8","6A3A"],("ED69F8","6A92"))
        self.assertEqual(positions["ED69F9","6A3A"],("ED69FD","6A92"))
        self.assertEqual(positions["ED6A14","6A3A"],("ED6A6C","6A92"))
        self.assertEqual(positions["ED7F9B","7FDD"],("E17F23","7F65"))
        self.assertEqual(positions["ED7F9B","7F9B"],("ED7FF3","7FF3"))

    def test_reject_changed_command_hook_or_storage(self):
        rom,base,report,*_ = self.parent
        for address in (loanne.FIRST+1,loanne.STOP,loanne.HOOK,loanne.STUB,loanne.MASKS):
            edited = bytearray(base)
            edited[address] ^= 1
            with self.subTest(address=address), self.assertRaisesRegex(ValueError,"Changed place|Occupied"):
                loanne.compile_page(rom,edited,report)


if __name__=="__main__":
    unittest.main()
