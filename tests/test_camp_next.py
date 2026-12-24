"""Exercise the new bank ranges, challenge controls and unchanged parent."""
from copy import deepcopy
import unittest

from tools import camp_next as nxt, latest, multibank as mb, regression as r, roster


class CampNext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = roster.build()
        cls.old = deepcopy(cls.parent[2:])
        cls.trial = nxt.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.old,self.parent[2:])
        self.assertEqual(r.sha(image),"4d7160f00a958ae1372e0e859fcfebfc1141aa62cc68ff700800cf0595863f67")
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,103,1215))
        self.assertEqual(report["used"],[8037,6715,8011])
        self.assertEqual(report["overflow_used"],[1525,0,0])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":374,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(image[nxt.ROBIN:nxt.START-61],b"\xff"*1464)
        self.assertEqual(image[nxt.DEST:nxt.DEST+1525],self.parent[1][nxt.ROBIN:nxt.START])
        for n,a,b in rows:
            if n not in (0x636,0x852):
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_bitmap_and_endpoints(self):
        normal,extra = nxt.bitmaps(self.trial[5])
        self.assertEqual(self.trial[1][mb.BITMAP:mb.TABLE],normal)
        self.assertEqual(self.trial[1][nxt.BITMAP:nxt.BITMAP+512],extra)
        self.assertEqual(sum(bin(b).count("1") for b in extra),64)
        for a,length in nxt.EXTRA:
            p = a+mb.BUS
            self.assertEqual(sum(nxt.bitmaps({p+1,p+length})[1]),129)
            for offset in (0,length+1):
                if p+offset==0xED6001:
                    self.assertEqual(nxt.bitmaps({p+offset})[0][1024],1)
                else:
                    with self.assertRaises(ValueError):
                        nxt.bitmaps({p+offset})
        self.assertEqual(len(nxt.test_bits()),1784)

    def test_gaps_from_directory(self):
        _,image,report,_,rows,_ = self.trial
        available = nxt.free_ranges(image,rows)
        self.assertEqual([b-a for a,b in available],[155,1464,13,181,11,1024,1536])
        self.assertEqual(report["script_gaps"][1],("2D6000",1464))
        with self.assertRaisesRegex(ValueError,"crosses"):
            nxt.free_ranges(image,[*rows,(0x856,0x2D5FFE,0x2D6001)])
        with self.assertRaisesRegex(ValueError,"Overlapping"):
            nxt.free_ranges(image,[*rows,(0x856,nxt.DEST,nxt.DEST+1)])
        changed = bytearray(image)
        changed[available[-1][0]] = 0
        with self.assertRaisesRegex(ValueError,"Occupied"):
            nxt.free_ranges(changed,rows)

    def test_challenge_layout(self):
        first,second = self.trial[3]["852"]["challenge"]
        self.assertEqual((first["padding"],second["extra"]),(1,1))
        self.assertEqual([row["pixels"] for item in (first,second) for row in item["rows"]],[26,144,87])
        data = self.trial[1]
        self.assertEqual(data[0x2D67E9:0x2D67EE],bytes.fromhex("4e0150 2c24"))
        self.assertEqual(data[0x2D67EE:0x2D680F],self.parent[1][nxt.HALT+6:nxt.QUESTION])
        self.assertEqual(data[nxt.WAIT:nxt.END],self.parent[1][nxt.WAIT:nxt.END])
        m = nxt.positions(self.parent,self.trial)
        self.assertEqual(m["ED6000","65F5"],("E1AA00","AFF5"))
        self.assertEqual(m["ED65F5","65F5"],("E1AFF5","AFF5"))
        self.assertEqual(m["ED65F5","6A92"],("ED65B8","6A92"))
        self.assertEqual(m["ED681E","6A92"],("ED67E1","6A92"))
        self.assertEqual(m["ED6845","6A92"],("ED680F","6A92"))
        self.assertEqual(m["ED6853","6A92"],("ED6853","6A92"))

    def test_reject_collision_or_altered_scene(self):
        rom,base,report,*_ = self.parent
        for addr in (nxt.CODE,nxt.BITMAP,nxt.HALT,nxt.WAIT,*[a for a,_ in nxt.EXTRA]):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                nxt.compile_pair(rom,image,report)


if __name__=="__main__":
    unittest.main()
