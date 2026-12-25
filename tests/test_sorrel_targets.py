import unittest
from tools import sorrel_targets as targets


class SorrelUpperTargets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=targets.parent()
        cls.trial=targets.apply(cls.control)

    def test_only_label_reader_and_spare_storage(self):
        self.assertEqual(targets.r.sha(self.trial),targets.SHA)
        self.assertEqual(targets.r.sha(self.control),targets.s.SHA)
        self.assertEqual(self.trial[0x244db:0x244df],targets.h('22804dea'))
        parts=targets.edits(self.control)
        self.assertEqual([p for p,data in parts if p<0x400000],[0x244d6,0x2a4b50,0x2d6070])
        for (p,data),(n,_)in zip(parts,parts[1:]):
            self.assertLessEqual(p+len(data),n)
        self.assertEqual(self.trial[0x446070:0x446090],self.control[0x446070:0x446090])
        self.assertEqual(self.trial[0x218270:0x218d40],self.control[0x218270:0x218d40])

    def test_guards(self):
        for ptr in (0x218270,0x618272,0x244d6,0x2a4b50,0x2a4d80,0x2d6070,0x446070,
                    0x41299a,0x3d1080,0x3d1100,0x3d1178,0x3ec22f,0x17e5e7):
            with self.subTest(pc=hex(ptr)),self.assertRaises(ValueError):
                image=bytearray(self.control)
                image[ptr]^=1
                targets.edits(image)
        for where,body in ((0x410000,'7182610200'),(0x410000,'7060ed1000'),
                           (0x400000,'22708261'),(0x400000,'5c8760ed'),(0x400000,'808761')):
            with self.subTest(reference=body),self.assertRaises(ValueError):
                image=bytearray(self.control)
                blob=bytes.fromhex(body)
                image[where:where+len(blob)]=blob
                targets.edits(image)

    def test_framing(self):
        for i,(text,size)in enumerate(zip(targets.LABELS,(224,192,192))):
            mask=targets.tiles(i)
            self.assertEqual(len(mask),2*size)
            self.assertEqual(mask[:16],mask[size:size+16])
            self.assertEqual(mask[:16],targets.h('fc85fc86')*4)
            self.assertLess(targets.cedar.batch.width(text),(size-16)//2)
        self.assertNotIn('Evil Ogre',targets.LABELS)

    @unittest.skipUnless((targets.ROOT_PROOF/'results.json').exists(),'Requires paired local title captures')
    def test_routes(self):
        report=targets.verify(targets.ROOT_PROOF,self.control,self.trial)
        self.assertEqual(report['assisted'],[16,-6,30]+[0]*17)
        self.assertEqual(sum(report[hero]['ram']for hero in targets.HEROES),181965)
        self.assertEqual(sum(report[hero]['visible']for hero in targets.HEROES),3525)
        self.assertEqual(sum(report[hero]['stack_only']for hero in targets.HEROES),41656)
        self.assertEqual(report['thomas']['selections'],{'Caldawing':45,'Archanoid':27,'Helldiver':20})
        self.assertEqual(report['khalid']['selections'],{'Caldawing':42,'Archanoid':10})
