"""Party actions on the Thomas and Khalid controller replays."""
from unittest import TestCase, skipUnless
from tools import thyme_actions as q


class ThymeActions(TestCase):
    def test_schedule(self):
        self.assertEqual(set(q.PANEL),{t for turns in q.TURNS.values()for t in turns})
        self.assertEqual({v[0]for v in q.PANEL.values()},set(q.META))
        self.assertEqual(len(q.VISIBLE),170)
        self.assertEqual([len(steps)for steps in q.FRAMES.values()],[4150,3470])
        for route,intervals in q.RESIDUE.items():
            for start,last in intervals:
                self.assertTrue(set(range(start,last+1))<=set(q.FRAMES[route]))
        for start,(_,first,_)in q.PANEL.items():
            self.assertEqual([t for t,s in q.VISIBLE.items()if s==start],list(range(first,first+34)))

    def test_placements(self):
        self.assertEqual([(name,width,margins)for _,_,_,width,name,margins,*_ in q.META.values()],
                         [("Brusque Slice",80,(3,8)),("Artful Slash",80,(9,10)),("Feint",80,(28,28)),
                          ("Blunt Strike",80,(9,10)),("Id Break",104,(30,31))])
        for _,_,_,width,name,margins,*_ in q.META.values():
            self.assertEqual(q.a.b.layout(name,width)[0],margins)
            self.assertLess(abs(margins[0]-margins[1]),10)
            self.assertEqual(len(q.a.pack(name,width,margins)),4*width+32)

    def test_id_break_right_edge(self):
        art=dict(q.recipe(None,q.PARAMS))[0x5ee800]
        self.assertEqual(len(art),480)
        for off in (0,240):
            self.assertEqual(art[off:off+16],bytes.fromhex("fc85fc86")*4)
            self.assertEqual(art[off+224:off+240],bytes.fromhex("fc84")*8)
        # Existing border tiles remain identical after the transfer.
        seed=bytearray(12288)
        for off in (0x510,0x710):
            seed[off:off+16]=bytes.fromhex("fc84")*8
        answer=q.tiles(seed,None,"id")
        for row in (0,1):
            pos=0x430+512*row
            self.assertEqual(answer[pos:pos+240],art[row*240:(row+1)*240])

    def test_kitchen(self):
        buf=bytearray(0x420000)
        old=q.tape(buf)
        pc=0x410000+5*0x84b
        buf[pc:pc+3]=bytes.fromhex("008453")
        new=q.tape(buf)
        self.assertEqual(len(new),len(old))
        self.assertEqual(old[:6899]+old[7173:],new[:6899]+new[7173:])
        keys=(6899,6939,6989,7019,7035,7060,7085,7109,7169)
        self.assertEqual([t for t in range(6899,7173)if new[t]==q.n.th.core.A],[t+j for t in keys for j in range(4)])

    @skipUnless(q.SRC.is_file(),"requires private Basil")
    def test_build(self):
        source=q.parent()
        blocks=q.edits(source)
        self.assertEqual(blocks,sorted(blocks))
        self.assertTrue(all(x+len(v)<=y for (x,v),(y,_)in zip(blocks,blocks[1:])))
        trial=q.apply(source)
        self.assertEqual(q.r.sha(trial),q.SHA)
        for pc,chunk in blocks:
            self.assertIn(pc>>16,(0x5e,0x3a))
            self.assertEqual(trial[pc:pc+len(chunk)],chunk)
        self.assertEqual(trial[0x5ed800:0x5edb00],source[0x5ed800:0x5edb00])
        self.assertEqual(trial[0x5eea00:],source[0x5eea00:])
        with self.assertRaises(ValueError):
            q.pair_images(source,trial[:-1])

    @skipUnless(q.SRC.is_file(),"requires private Basil")
    def test_collision(self):
        source=bytearray(q.parent())
        for pc in (0x5e62df,0x3a57e8,0x3a5e1c,0x3fe0cb,0x1ee900,0x5ee900,0x2f4800,0x3d2ce8,0x3d2874):
            source[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                q.guard(source)
            source[pc]^=1
        source[0x610101:0x610104]=bytes.fromhex("80db5e")
        with self.assertRaisesRegex(ValueError,"reference"):
            q.guard(source)

    @skipUnless((q.ROOT/"results.json").is_file(),"requires private Thyme replay")
    def test_controller(self):
        import json
        result=q.verify(q.ROOT,q.parent(),q.apply(q.parent()))
        self.assertEqual(json.loads(json.dumps(result)),json.loads((q.ROOT/"results.json").read_text()))
        self.assertEqual(result["thomas"]["visible"],102)
        self.assertEqual(result["khalid"]["visible"],68)
        self.assertEqual(result["thomas"]["temporary"],2031)
        self.assertEqual(result["khalid"]["temporary"],1732)
        self.assertEqual(result["mesen"]["knee"],(0,0))
        self.assertEqual(result["mesen"]["reject"],(496,820))

    @skipUnless((q.r.WORK/"thyme/trial/combat/results.json").is_file(),"requires integrated Thyme replay")
    def test_combined(self):
        from tools import thyme
        import json
        root=thyme.FINAL/"combat"
        trial=thyme.read()
        control=(thyme.FINAL/"no_battle.sfc").read_bytes()
        result=q.verify(root,control,trial)
        self.assertEqual(json.loads(json.dumps(result)),json.loads((root/"results.json").read_text()))
        self.assertEqual(result["thomas"]["memory"],q.KITCHEN_RAM)
        self.assertNotEqual(result["thomas"]["memory"],q.PROOF["thomas"][0])
        self.assertEqual(result["thomas"]["video"],q.PROOF["thomas"][1])
        self.assertEqual(result["khalid"]["memory"],q.PROOF["khalid"][0])
        self.assertEqual(result["khalid"]["video"],q.PROOF["khalid"][1])
        self.assertEqual(set(result["mesen"]),set(q.CASES))
