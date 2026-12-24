"""Check the victory renderer, its inputs, and the two-actor regression."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools import gain_spruce as g, linden_build, roster, storage


class PartyGains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = linden_build.build()
        cls.base = cls.parent[1]
        cls.image = g.apply(cls.base)
        cls.edits = g.edits(cls.base)

    def test_map(self):
        self.assertEqual(g.r.sha(self.image),"50e5e656cb235f4c4a41e588cb4672c6227e763752d3d5305f1313c5998cd26e")
        self.assertEqual(self.image,roster.combine(self.parent,self.edits,replacements=g.REPLACEMENTS)[1])
        self.assertEqual([(p,len(row)) for p,row in self.edits],
                         [(0x18DB70,144),(0x236880,61),(0x3DA88C,90)])
        total = sum(self.image)&65535
        self.assertEqual(struct.unpack_from("<HH",self.image,0xFFDC),(total^65535,total))
        self.assertEqual(self.image[0x23687F],255)
        self.assertEqual(self.image[0x2CD0F:0x2CE54],self.base[0x2CD0F:0x2CE54])
        for start,end in storage.BATTLE_TABLES:
            self.assertEqual(self.image[start:end],self.base[start:end])

    def test_guards(self):
        for pos in (*[p for p,_,_ in g.GUARDS],*[p for p,_ in self.edits],0x3D9A5E,
                    0x2F5F00,0x2F5C0A,0x2FDFC0,0x2FDFE0,0x2F2862,0x2F2882):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                changed = bytearray(self.base)
                changed[pos] ^= 1
                g.edits(changed)

    def test_shared_lettering(self):
        windows = set()
        for calls in g.CASES.values():
            for _,_,_,stat,window,_,_ in calls:
                row,col = divmod(window,256)
                tile = struct.unpack_from("<H",self.image,0x17E5E3+(col&254))[0]
                windows.add((tile//2,row*8-1))
                health = stat=="HP"
                span = 104 if health else 120
                self.assertLessEqual(tile+span*2,512)
                text = stat+" Increased!"
                expected = g.reward_willow.text_strips(text,span,(span-g.batch.width(text))//2,speech=True)
                for i,addr in enumerate((0x2F5F00,0x2F5C0A)):
                    data = bytearray(self.image[addr:addr+240])
                    if stat!="WP":
                        patch = (0x2FDFC0 if health else 0x2F2862)+32*i
                        data[32:64] = self.image[patch:patch+32]
                    self.assertEqual(data[16:224] if health else data,expected[i])
        self.assertEqual(windows,{(128,151),(136,55),(80,135)})

    def test_whirlwind_follow_up(self):
        # Correct draw calls alone do not establish that Thomas kept the
        # second award. Verify both the timing and the saved character data.
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            party = bytearray(640)
            party[::128] = bytes((4,0,1,2,3))
            (d/"party.bin").write_bytes(party)
            record = bytearray(0x46A)
            record[:640:128] = bytes(range(5))
            record[0x322] = 2
            record[128+27],record[384+22] = 10,75
            (d/"players.bin").write_bytes(record)
            trace = """9800 000000
12193 C2DB7C 2500 FE68E6 0404 0105 0004 00 153D 0F1D 05 0 0 100
12232 C2CDDE 2380 FD9A5E 110C 1112 0009 00
12232 C2CDE2 2380 FD9A5E 110C 1112 0009 00
12278 C2CD9E 2480 FD9A5E 1313 1317 0008 03
12279 C2CDA2 2480 FD9A5E 1313 1317 0008 03
12435 000001
"""
            (d/"trace.tsv").write_text(trace)
            record[128+27] = 11
            (d/"end.bin").write_bytes(record)
            with self.assertRaisesRegex(ValueError,"committed"):
                g.events(d,"2")
            record[384+22] = 84
            (d/"end.bin").write_bytes(record)
            self.assertEqual(g.events(d,"2"),[(1,"WP",10,11),(3,"HP",75,84)])
            (d/"trace.tsv").write_text(trace.replace("12232 C2CDE2","12233 C2CDE2"))
            with self.assertRaisesRegex(ValueError,"timing"):
                g.events(d,"2")
