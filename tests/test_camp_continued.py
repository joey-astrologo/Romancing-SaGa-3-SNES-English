"""Keep the live location, live actor and adjacent camp dialogue intact."""
from copy import deepcopy
import unittest

from tools import camp_continued as request, field_build, latest, regression as r


class CampContinued(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = field_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = request.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"b3f5838bda499ffd46176f973b5298387ef1bcc3adc217dd092e0a1df9ebf22e")
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,104,1253))
        self.assertEqual(report["used"],[8037,6868,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":412,"EF":347})
        self.assertEqual(sum(length for addr,length in report["script_gaps"]),4231)
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(image[request.HOOK:request.HOOK+4],bytes.fromhex("5c6059e1"))
        self.assertEqual(report["request_parent"],r.sha(self.parent[1]))
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D651F,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D6801],self.parent[1][request.START:request.FIRST])
                self.assertEqual(image[request.STOP:b],self.parent[1][request.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_cursors_and_names(self):
        image = self.trial[1]
        event = self.trial[3]["852"]["request"]
        self.assertEqual((event["place"],event["actor"]),(0xED687B,0xED68D5))
        self.assertEqual(image[0x2D6879:0x2D687B],bytes.fromhex("3b08"))
        self.assertEqual(image[0x2D68D3:0x2D68D7],bytes.fromhex("4a06e72c"))
        m = request.cursor_map(self.trial)["852"]
        self.assertEqual({k:v for k,v in m.items() if 0xED6801<=v<=0xED68D6},
                         {0xFC279B:0xED6801,0xFC27AA:0xED6832,0xFC27AB:0xED6833,
                          0xFC27B9:0xED6879,0xFC27C1:0xED6884,0xFC27C2:0xED6885,
                          0xFC27C3:0xED68D3,0xFC27D7:0xED68D6})
        self.assertEqual(len([v for v in self.trial[5] if 0xED6801<v<0xED68D6]),38)

    def test_three_waits_and_scroll(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            sequence = request.field_sequence(cart,changed)
            waits = [(i,pc) for i,(pc,end) in enumerate(sequence) if end=="6A92"
                     and cart[1][int(pc,16)-0xC00000]==0x2C]
            self.assertEqual([i for i,pc in waits],list(range(13,21))+list(range(47,51))+
                             list(range(76 if changed else 73,81)))
            self.assertEqual(sequence[-1],("ED68D6","6A92"))

    def test_reject_changed_source_or_occupied_space(self):
        rom,base,report,*_ = self.parent
        for addr in (request.CODE,request.MASKS+447,request.HOOK,request.FIRST,request.STOP):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                request.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
