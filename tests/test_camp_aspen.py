"""Regression coverage for live names and variable-width camp text."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import birch_build, camp_aspen as camp, compatibility, latest, regression as r


class CampAspen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = birch_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_fixed_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"cac6813eb11c8256015a980d9a0d200998d93595a3b6ba4eca896294fcb57c7b")
        self.assertEqual(report["aspen_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,116,1600))
        self.assertEqual(rows,self.parent[4])
        for key in ("scripts","events","script_gaps","by_bank","used","overflow_used"):
            self.assertEqual(report[key],self.parent[2][key])
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])
        normal,extra = camp.nxt.bitmaps(bits)
        self.assertEqual(image[camp.mb.BITMAP:camp.mb.BITMAP+len(normal)],normal)
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+len(extra)],extra)

    def test_live_name_addresses(self):
        event = self.trial[3]["852"]
        parent = self.parent[3]["852"]
        for key,pos,old,new in camp.layout(event):
            self.assertEqual(event[key]["actor"],parent[key]["actor"])
            actor = event[key]["actor"]-camp.mb.BUS
            self.assertEqual(self.trial[1][actor-2:actor],bytes.fromhex("4a06"))
            self.assertEqual(len(old),len(new))
            self.assertEqual(sum(map(len,old)),sum(map(len,new)))
            self.assertEqual(self.trial[1][pos:pos+sum(map(len,new))],b"".join(new))
            self.assertTrue(bytes.fromhex(event["copy"])[event[key]["relative"]:].startswith(
                bytes.fromhex(event[key]["body"])))
        mapping = camp.cursor_map(self.trial)["852"]
        self.assertEqual(mapping[0xFC251E],0xED5FBF)
        self.assertEqual(mapping[0xFC26EB],0xED6663)
        self.assertEqual(len(camp.moves(event)),32)

    def test_name_spacing(self):
        for tag,old,new in (("grove",14,5),("north",14,5),("escort",17,4),("request",11,6)):
            for changed,expected in ((False,old),(True,new)):
                ink = camp.expected_rows(tag,changed,None,0,0)[-1]
                boundary = 64 if tag=="request" else 48
                gap = min(x for x,y in ink if x>=boundary)-max(x for x,y in ink if x<boundary)-1
                self.assertEqual(gap,expected)
        for comma,pos in ((True,camp.hello.MASKS),(False,camp.escort.MASKS+320)):
            self.assertEqual(self.trial[1][pos:pos+192],camp.masks(comma))
            self.assertTrue(all(0<=x<48 and 0<=y<16 for x,y in camp.name_ink(comma)))

    def test_reject_changed_source(self):
        for pos in (camp.hello.MASKS,camp.escort.MASKS+320,0x2D60FF,0x2D63DC,0x2D6501,0x2D68CB):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_actor_fixture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for key in camp.guard.CASES:
                camp.replay(Path(tmp),key+"-trial",self.trial,True)
                env = runner.call_args.kwargs["env"]
                self.assertEqual([env["RS_"+k] for k in ("GROVE","NORTH","ESCORT","REQUEST")],
                                 ["ED60FA","ED63D7","ED64FF","ED68D3"])
                self.assertEqual(Path(env["RS_BANK"]).name,"camp_aspen.lua")
                self.assertEqual(bool(env["RS_GUARD_NAME"]),key!="default")

    def test_opening_trace(self):
        steps = []
        delta = -478
        event = self.trial[3]["852"]
        moved = camp.moves(event)
        for line in (r.TEST/"grove-reply.tsv").read_text().splitlines():
            frame,pc,code,*rest = line.split()
            pos = int(pc,16)
            if pos>>16==0xED:
                pos += delta
            if pos in moved:
                pos = moved[pos]
                code = f"{self.trial[1][pos-camp.mb.BUS]:02X}"
            steps.append((int(frame),pos,int(code,16),*rest))
        check = compatibility.grove_exchange
        self.assertEqual(len(check(steps,self.trial[5],delta,aspen=True)),77)
        with self.assertRaises(ValueError):
            check(steps,self.trial[5],delta)
        with self.assertRaises(ValueError):
            check(steps,self.trial[5]-{0xED6105},delta,aspen=True)

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in ("mikhail","mikhail-base","renamed-base","renamed-trial","custom-base","custom-trial"):
                folder = root/key
                folder.mkdir()
                for _,_,shot,page in camp.PANELS:
                    file = shot if key.startswith("mikhail") else f"page{page}"
                    (folder/(file+".png")).write_bytes(file.encode())
            camp.gallery(root)
            html = (root/"camp-aspen-review.html").read_text()
            for label in ("Birch","Aspen"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),12)
            self.assertEqual(html.count("data:image/png;base64,"),24)


if __name__=="__main__":
    unittest.main()
