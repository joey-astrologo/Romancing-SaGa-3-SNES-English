"""The wallet limit and the final timed window."""
import json
import unittest

from tools import bank_check as bank, batch, regression as r, return_check, sfc, windows as w


class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(cls.rom)}

    def test_wallet_limit(self):
        p = w.Program(self.rom,self.bounds)
        p.analyze(0x8A7)
        ops = p.event(0x8A7)
        self.assertEqual(ops[0x3C453F],w.Op(0x3C453F,0x4C))
        self.assertEqual(ops[0x3C453F].successors(),(0x3C4540,0x3C4542))
        self.assertEqual(ops[0x3C4540],w.Op(0x3C4540,w.DEST,(0x8AA,)))
        self.assertEqual(set(p.exits),{0x8AA,0x8A9})
        self.assertEqual(ops[0x3C455F].options,2)

    def test_timed_window(self):
        self.assertEqual(w.dimensions(self.rom,0x28),(15,12))
        with self.assertRaises(ValueError):
            w.dimensions(self.rom,0x29)
        p = w.Program(self.rom,self.bounds)
        starts = p.analyze(0xB1B)
        self.assertEqual(starts[0x3CC34E],{(0,w.Window(15,12))})
        self.assertEqual(p.event(0xB1B)[0x3CC38A].code,0x39)
        for n in (0x8A7,0xB1B):
            a,b = self.bounds[n]
            self.assertEqual(b"".join(op.encode() for op in p.event(n).values()),self.rom[a:b])

    def test_gate_requires_two_valid_paths(self):
        for raw in ("4C","4C 08","4C 08 AA","4C 3C 00 01 28"):
            data = bytes.fromhex(raw)
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                w.decode(data,0,len(data))

    def test_reject_bad_template(self):
        pos = w.TABLE+0x28*16+9
        data = bytearray(self.rom)
        data[pos] = 16
        with self.assertRaises(ValueError):
            w.dimensions(data,0x28)
        data[pos-16:pos-14] = bytes([15,12])
        with self.assertRaises(ValueError):
            w.dimensions(data,0x27)

    def test_no_double_counting(self):
        trace = [(7861,"event","8A7 FC 453B 459A"),(7862,"limit","10000"),(7862,"wallet","1200 70000"),
                 (7972,"chosen","00 02"),(7988,"select","00 02"),(7997,"combined","1200 71200"),
                 (8004,"balance","10000 61200")]
        self.assertEqual(bank.check_money("take0",trace),[10000,61200])
        for i,value in ((1,"9999"),(4,"01 02"),(5,"1200 70000"),(6,"10000 60000"),(6,"10000 61201")):
            changed = list(trace)
            changed[i] = (*trace[i][:2],value)
            with self.subTest(i=i),self.assertRaises(ValueError):
                bank.check_money("take0",changed)


class BankTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.trials = bank.build()

    def test_budget_and_controls(self):
        refs = json.loads((r.TEST/"bank.json").read_text())
        for n,(image,info,items) in self.trials.items():
            self.assertEqual(refs["images"][f"{n:03X}"],r.sha(image))
            self.assertEqual(len(items),len(info["ranges"]))
            ops = w.Program(self.rom,{k:(a,b) for k,_,a,b in sfc.event_ranges(self.rom)}).event(n)
            for item,(a,b) in zip(items,info["ranges"]):
                start,stop = (int(item[key],16) for key in ("offset","stop"))
                self.assertEqual(image[b-0xC00000],self.rom[stop])
                payload = image[a-0xC00000:b-0xC00000]
                self.assertEqual(len(list(return_check.dispatches(payload))),
                                 sum(start<=pc<stop for pc in ops))

    def test_menu_overflow_is_rejected(self):
        ops = w.decode(self.rom,bank.Bank.START,bank.Bank.END)
        with self.assertRaisesRegex(ValueError,"budget"):
            bank.pack(ops,0x3C4552,0x3C4555,("Withdraw.",))
        self.assertEqual(batch.width("Withdraw."),52)
        self.assertEqual([p["rows"][0]["text"] for p in self.trials[0x8A7][2]],
                         ["Withdraw funds?","Yes.","Not right now."])

    def test_last_row_leaves_room_and_name_fits(self):
        _,_,items = self.trials[0xB1B]
        for length in (4,8):
            rows = list(bank.verse_rows(self.rom,items,bytes(range(0x87,0x87+length))))
            self.assertEqual(len(rows),12)
            self.assertEqual(rows[3][1],11 if length==4 else 14)
            self.assertTrue(all(1<=blocks<15 and max(x for x,_ in ink)<224 for ink,blocks in rows))
        self.assertNotIn(0x24,bytes.fromhex(items[-1]["payload"]))
