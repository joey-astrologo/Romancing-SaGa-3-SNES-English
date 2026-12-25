import unittest

from tools import oregano_menu as o


@unittest.skipUnless((o.marjoram.FINAL/'test.sfc').is_file(),'Local Marjoram image')
class ArmyMenu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=o.marjoram.read()
        cls.image=o.apply(cls.control)

    def test_rebuild(self):
        self.assertEqual(o.r.sha(self.image),o.SHA)
        self.assertEqual(self.control[o.SOURCE:o.SOURCE+12*64],self.image[o.SOURCE:o.SOURCE+12*64])
        self.assertEqual(self.control[0x2c0000:0x2c8000],self.image[0x2c0000:0x2c8000])
        self.assertEqual([len(data)for _,data in o.edits(self.control)],[21,2048,1536,119,1280])
        for pc in (o.SOURCE+6*12,o.HOOK,o.NATIVE,o.SELECT,o.CODE,o.MASKS,o.END-1):
            damaged=bytearray(self.control)
            damaged[pc]^=1
            with self.assertRaises(ValueError):
                o.apply(bytes(damaged))
        with self.assertRaises(ValueError):
            o.apply(self.image)

    def test_dispatch(self):
        # Only 36 post-read offsets select the alternative graphic masks.
        image=self.image
        addresses=[]
        for i,(slot,_,_,name,raw) in enumerate(o.LABELS):
            pos=0
            points=set()
            for j in range(6):
                pos+=1+(bytes.fromhex(raw)[pos]<0x24)
                address=0x52c0+slot*12+pos
                addresses.append(address)
                where=0x680c00+2*address
                off=int.from_bytes(image[where:where+2],'little')+0x680000
                self.assertEqual(off,o.MASKS+o.glyph(6*i+j))
                for x in range(16):
                    for y in range(14):
                        if image[off+8*(x//8)+128*(y//8)+y%8]&(128>>(x%8)):
                            points.add((16*j+x,y+1))
            self.assertEqual(o.lettering(name),points)
        self.assertEqual(len(set(addresses)),36)
        for p in range(0x5200,0x5500):
            where=0x680c00+2*p
            self.assertEqual(image[where:where+2]!=bytes(2),p in addresses)
        for i in range(1024):
            pos=o.NATIVE+2*i
            self.assertEqual(int.from_bytes(image[pos:pos+2],'little'),(((i&0x3f8)*4)+(i&7)*2)*8)

    def test_clocks(self):
        # Original eight 8-bit STZs in each of eight iterations and the
        # 380-clock glyph arithmetic. X increments and branch costs cancel.
        budget=8*8*26+380
        common=18+8*4*34+24  # REP, word clears and long jump
        tail=166  # TAY, STY, bank setup and long jump back
        ordinary=132+116+tail+18+13*36+14
        adjacent=272+116+tail+18+7*36+3*22+24
        translated=266+tail+18+10*36+2*24+28*2
        self.assertEqual({budget},{common+ordinary,common+adjacent,common+translated})

    @unittest.skipUnless((o.ROOT/'final/index.html').is_file(),'Local command pair')
    def test_replay(self):
        report=o.verify(o.ROOT/'final',self.control,self.image)
        self.assertEqual([report[k]for k in ('trace','battle','strip_changes','menus','matched_other_pictures')],
                         [49130,19700,4403,3,17])
        self.assertEqual(list(report['labels'].values()),[84,67,50,56,60,90])

    @unittest.skipUnless((o.ROOT/'final/index.html').is_file(),'Local command pair')
    def test_fails_closed(self):
        left,right=[o.samples(o.ROOT/'final'/name)for name in ('control','trial')]
        i=32562-30137
        frame,digest,graphics=right[i]
        for value in ((digest,bytes(384)),(bytes(32),graphics)):
            right[i]=(frame,*value)
            with self.assertRaises(ValueError):
                o.compare_tiles(self.control,left,right)

    @unittest.skipUnless((o.ROOT/'spells/ordinary/sha256.txt').is_file(),'Local spell recordings')
    def test_battle_spells(self):
        stats=o.spells(o.ROOT,self.image)
        self.assertEqual([stats[k]for k in ('count','slots','distinct','casts')],[116,5,42,57])
