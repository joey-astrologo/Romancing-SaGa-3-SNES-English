"""Cold-start Thomas, the Podorui cave flag, and the real Pidona jewel."""
import unittest

from tools import thomas_pidona as t


class ThomasRoute(unittest.TestCase):
    def test_dialogue_map(self):
        lines = t.source()
        self.assertEqual(set(lines),set(t.MATCHES))
        self.assertEqual(lines[45561].strip(),"Should we go in...?⏸")
        self.assertTrue(lines[45591].startswith("Velcome, Lady [*NPCname $06]."))
        self.assertNotIn("[*NPCname $05]",lines[45617])
        self.assertIn("[*NPCname $05]",lines[45670])
        self.assertIn("[*member $00]",lines[72290])
        self.assertIn("House of Claudius",lines[72324])
        self.assertIn("[*NPCname $03]",lines[58118])
        self.assertTrue(lines[58223].startswith("Your grandfather and mine were brothers"))
        for at in t.MATCHES.values():
            self.assertEqual(sum(lo <= at < hi for lo,hi,_ in t.SCRIPTS.values()),1)

    def test_controller_only(self):
        data = t.tape()
        self.assertEqual(t.r.sha(data), t.TAPE)
        self.assertEqual(len(data), t.STOP)
        self.assertEqual(t.SHOTS,tuple(sorted(set(t.SHOTS))))
        self.assertEqual(t.SHOTS[-1], t.STOP)
        self.assertEqual(data[84454:84458],bytes([9])*4)
        self.assertEqual(data[84749:84752],bytes([t.core.A])*3)
        self.assertEqual(data[84987],t.core.DOWN)
        self.assertEqual(data[132079],t.core.DOWN)
        self.assertEqual(data[132145],t.core.A)
        self.assertEqual([i+1 for i,k in enumerate(data) if k==t.core.A and i>133823 and data[i-1]!=k],
                         list(range(134260,136061,300)))

    @unittest.skipUnless((t.ROOT/"cinnamon/core.json").is_file(),"Needs local Cinnamon replay")
    def test_actual_quest(self):
        result = t.verify()
        self.assertEqual(result["control"],136221)
        self.assertEqual((result["victories"],result["aurums"],result["jewel"]),(13,2620,1))
        self.assertEqual(result["pidona"],[(125000,0),(128609,1),(130639,2),(132322,3),(136062,4)])

    @unittest.skipUnless((t.ROOT/"cinnamon/core.json").is_file(),"Needs local Cinnamon replay")
    def test_reject_broken_quest(self):
        for tick,addr in ((84830,0xf4aa),(126601,0xf483),(128770,0xf4c5),(130318,0xf339),
                          (132301,0xf31a),(133357,0xf319),(137414,0xf300)):
            with self.subTest(tick=tick,addr=addr):
                raw=bytearray((t.ROOT/f"cinnamon/w{tick}.bin").read_bytes())
                raw[addr]^=0x10 if addr==0xf4aa else 1
                with self.assertRaises(ValueError):
                    t.check_ram(tick,raw)

    @unittest.skipUnless((t.ROOT/"snow/core.json").is_file()and(t.ROOT/"cinnamon/core.json").is_file(),
                         "Needs the paired cold replays")
    def test_clove_replay(self):
        result=t.verify("snow")
        self.assertEqual(result["control"],136221)
        self.assertEqual(result["pidona"],[(125000,0),(128618,1),(130643,2),(132322,3),(136062,4)])
        stats=t.compare()
        self.assertEqual(stats["first_change"],126466)
        self.assertEqual(len(stats["changed_pictures"]),13)
        self.assertEqual(stats["bank_samples"],20)
