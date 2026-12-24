"""Party skill lettering, ROM containment and assisted replay checks."""
import struct
import unittest

from tools import gain_alder as g, roster, spruce_build


class AlderGains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = spruce_build.build()
        cls.base = cls.parent[1]
        cls.image = g.apply(cls.base)
        cls.edits = g.edits(cls.base)

    def test_exact_replacements(self):
        self.assertEqual(g.r.sha(self.image),"4936164ea7ec8c38bfea7802f3668c6bf5455b97111afdf3061b02b63111bd46")
        self.assertEqual([(p,len(data)) for p,data in self.edits],
                         [(0xFF0D,163),(0x2FFF86,122),(0x3FFA8F,113)])
        self.assertEqual(self.image,roster.combine(self.parent,self.edits,replacements=g.REPLACEMENTS)[1])
        self.assertEqual(self.image[0xFFB0:0xFFDC],self.base[0xFFB0:0xFFDC])
        self.assertEqual(self.image[0x2CD0F:0x2DF70],self.base[0x2CD0F:0x2DF70])
        self.assertEqual(self.image[0x3FFA8F:0x3FFAC3],self.base[0x3FFA8F:0x3FFAC3])
        check = sum(self.image)&65535
        self.assertEqual(struct.unpack_from("<HH",self.image,0xFFDC),(check^65535,check))

    def test_rejects_edited_inputs(self):
        for p in (*g.REPLACEMENTS,0x2CE3B,0x17E5E3,0x3D9808,0x2DD54,0x3D9A5E,0x3A5A80,
                  0x2DD000,0x3DED91,0x3A5F93):
            with self.subTest(pos=hex(p)),self.assertRaises(ValueError):
                image = bytearray(self.base)
                image[p] ^= 1
                g.edits(image)

    def test_absolute_pen(self):
        # Check every slot against the exact compact text table left by Linden.
        for i,cells in enumerate(g.solo.CELLS):
            pos = 0xFF84+4*i
            _,n,pen,entry = self.image[pos:pos+4]
            _,tile,span = g.solo.GEOMETRY[cells]
            text = g.solo.LABELS[i]+" Up!"
            self.assertEqual(n,cells)
            # Solo entry points keep their original absolute pen.
            col = {11:14,10:15,8:17,7:18}[cells]
            local = (pen+self.image[0x2FFFEB+col])&255
            self.assertEqual(local,(span-g.solo.batch.width(text))//2)
            self.assertEqual(self.base[pos+2],local+tile//2)
            self.assertEqual(self.base[pos+3],entry)
        # The native tile for Katarina's Bow bubble is one cell to the
        # right of the established English anchor. The code compensates.
        tile, = struct.unpack_from("<H",self.image,0x17E5E3+0x12)
        self.assertEqual(0x8200+13*512+tile,0x9D00)
        self.assertEqual(tile-16,g.solo.GEOMETRY[7][1])

    def test_party_centering(self):
        # First native column, first pixel inside the border, end of
        # the fill, and the skill IDs observed in that window.
        windows = (
            (10,64,208,(0,1,2,5,6,7,8,9)), (11,64,194,(10,)),
            (12,78,222,(1,)), (13,78,194,(4,)), (14,92,194,(3,)),
            (16,106,250,(0,1,5,6,8,9)), (17,106,236,(10,)),
            (19,120,236,(4,)), (20,134,236,(3,)),
        )
        for col,start,end,ids in windows:
            tile, = struct.unpack_from("<H",self.image,0x17E5E3+(col&0xFE))
            bias = self.image[0x2FFFEB+col]
            for i in ids:
                local = (self.image[0xFF86+4*i]+bias)&255
                width = g.solo.batch.width(g.solo.LABELS[i]+" Up!")
                left = tile//2+local-start
                right = end-tile//2-local-width
                with self.subTest(col=col,id=i):
                    self.assertGreaterEqual(min(left,right),11)
                    self.assertLessEqual(abs(left-right),1)

    def test_assisted_usage_and_caps(self):
        actors,field = bytearray(0x500),bytearray(0x46A)
        actors[0x280::128] = bytes(g.PARTY)
        actors[0x32] = field[0x322] = 2
        winners = set()
        for case,awards in g.CASES.items():
            battle,players = g.setup(case,actors,field)
            self.assertEqual(battle[0x32],2 if case=="forest" else 30)
            for slot,who in enumerate(g.PARTY):
                i = g.skill(case,slot)
                p = 0x280+128*slot
                expected = 0xC000 if case=="khalid" and slot==0 else 0x8000>>i
                self.assertEqual(struct.unpack_from("<H",battle,p+0x34)[0],expected)
                for buf,start in ((battle,p),(players,who*128)):
                    self.assertEqual(buf[start+0x25+i],1)
                    self.assertEqual(buf[start+0x1B],250)
                    self.assertEqual(buf[start+0x1D],250)
                    self.assertEqual(struct.unpack_from("<H",buf,start+0x16)[0],999)
            winners.update(g.skill(case,slot) for slot,_ in awards)
        self.assertEqual(winners,set(range(11)))
        self.assertEqual(sum(map(len,g.CASES.values())),26)
        self.assertEqual(actors[0x32],2)
        actors[0x32] = 30
        with self.assertRaisesRegex(ValueError,"forest setup"):
            g.setup("forest",actors,field)
