import unittest
from unittest.mock import patch
from tools import batch, camp_supplies as cs, camp_hazel, juniper_checks, latin, rowan_build
from tools import juniper_drop, rowan_expansion, regression as r


class Supplies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=rowan_build.build()
        cls.base=juniper_checks.english(cls.parent,mp=True)[0]
        cls.compiled=cs.compile_event(cls.base,cls.parent[5])
        cls.image=cs.build(cls.base,cls.parent[5])

    def test_words_and_ink(self):
        lines=cs.layout()
        self.assertEqual(list(map(len,lines.values())),[2,2,6,1])
        self.assertEqual(lines[61252][4],["between here and Podorui, either."])
        ink=latin.compose(lines[61252][4][0],batch.FONT)[0]
        self.assertEqual(camp_hazel.word_gaps(ink),[5,5,5,5])
        self.assertEqual(lines[61239][-1][-1],lines[61274][0][1])
        with patch.dict(cs.BREAKS,{61177:((8,),())}),self.assertRaises(ValueError):
            cs.layout()

    def test_placements(self):
        data,bits,live,waits,moved=self.compiled
        self.assertEqual((len(data),len(bits),len(waits)),(1232,209,11))
        self.assertEqual(self.image[cs.DEST:cs.DEST+len(data)],data)
        self.assertEqual([self.image[p:p+2].hex() for p in live],["4a03","3b0b","4a03"])
        self.assertEqual(self.image[moved[0x74cf]:moved[0x74cf]+2],b"\x4a\x06")
        self.assertEqual(self.image[cs.ENTRY:cs.ENTRY+5].hex(),"003042d034")
        self.assertEqual(self.image[cs.SOURCE:0x437724],self.base[cs.SOURCE:0x437724])
        self.assertEqual(self.image[cs.DEST:cs.DEST+70],self.base[cs.SOURCE:cs.SOURCE+70])
        for pos in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(self.image[pos:pos+2],"little"),sum(self.image)&65535)
        self.assertEqual({cs.DEST+i+1 for i in range(len(data)) if
                          self.image[cs.juniper_bank.BITMAP+0x600+i//8]&(1<<(i%8))},bits)
        with self.assertRaises(ValueError):
            cs.build(self.image,self.parent[5])

    def test_recorded_screens(self):
        root=r.WORK/"camp-supplies"/r.sha(self.image)[:8]
        if not root.is_dir():
            self.skipTest("Private Thomas replays unavailable")
        for key in camp_hazel.CASES:
            ref=r.WORK/"rowan4/expanded/thomas853"/(key+"-trial")
            info=cs.verify_one(root/key,ref,self.image,self.compiled,key)
            self.assertEqual(len(info["pages"]),11)

    def test_natural_award(self):
        root=r.WORK/"juniper-drop"
        if not root.is_dir():
            self.skipTest("Private forest replays unavailable")
        result=juniper_drop.verify(root,self.parent)
        self.assertEqual(result["samples"],277)
        self.assertEqual(result["aligned"],rowan_expansion.ALIGNED)

    def test_julian_together(self):
        from tools import camp_julian, camp_literal
        base=camp_julian.build(camp_literal.build(self.base))
        data=cs.build(base,self.parent[5])
        self.assertEqual(r.sha(data)[:8],"3fcd9811")
        folder=r.WORK/"camp-supplies"/r.sha(data)[:8]
        if folder.is_dir():
            result=cs.check_combination(folder,r.WORK/"rowan4/expanded/thomas853",base,self.parent[5])
            self.assertEqual(result["field"]["transitions"],166)
