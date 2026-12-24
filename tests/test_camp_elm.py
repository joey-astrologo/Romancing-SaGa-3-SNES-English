"""Steam wording, the shared report, grant jumps and preserved return slots."""
import unittest
from unittest.mock import patch

from tools import batch,camp_elm as c,juniper_merge,juniper_tavern,latin,rowan_build


class ElmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row=rowan_build.build()
        cls.parent=juniper_tavern.expanded(cls.row)
        cls.programs=c.compile_events(cls.parent)
        cls.image=c.build(cls.parent)

    def test_archive_and_layout(self):
        src=c.source_pages()
        self.assertEqual({k:tuple(" ".join(page) for page in pages) for k,pages in c.layout().items()},src)
        self.assertEqual((len(src),sum(map(len,src.values()))),(18,29))
        self.assertEqual(src[61819],("This Radom—is he a good general?",))
        self.assertEqual(src[61763],("Hurrah!",))
        self.assertEqual(latin.letter("—",batch.FONT),
                         ({(x,y) for x in range(8) for y in (7,8)},9))
        self.assertEqual(set(c.LIVE),{61715,61779,61799,61808,61844,61883,61892})
        with patch.object(c,"SOURCE","changed"),self.assertRaises(ValueError):
            c.layout()

    def test_controls(self):
        expected={0x859:(803,150,8,"6c276da35cd4c586879248d6feab6c5c423344408a1c03ce4fb08c729a69e2e9"),
                  0x85A:(1628,322,21,"45d637da34b25fd14314f0eef61282141a51173a3bd2ee98fa8b94d4f288b216")}
        for e,info in self.programs.items():
            self.assertEqual((len(info["data"]),len(info["bits"]),len(info["waits"]),c.r.sha(info["data"])),expected[e])
            start,limit,dest=c.EVENTS[e]
            self.assertEqual(self.image[dest:info["end"]],info["data"])
            unchanged=set(range(start,limit))-{p for a,b in c.SPANS.values() for p in range(a,b)}
            self.assertEqual(set(info["moved"]),unchanged|{limit})
            for old in unchanged:
                self.assertEqual(self.image[info["moved"][old]],self.parent[old])
            for p in info["bits"]:
                self.assertTrue(0x50<=self.image[p-1]<=0x5F)
            for n,i,p in info["waits"]:
                self.assertEqual(self.image[p],0x2C)
        self.assertEqual(self.image[0x421013:0x42101C],bytes.fromhex("420142011001085A24"))
        self.assertEqual(self.programs[0x859]["moved"][0x4378F8],0x42101B)
        marker=c.juniper_bank.BITMAP
        self.assertEqual({0x420000+p+1 for p in range(4096,12288) if self.image[marker+p//8]&(1<<(p%8))},
                         self.programs[0x859]["bits"] | self.programs[0x85A]["bits"])

    def test_name_guards(self):
        code,masks=c.assemble(self.programs)
        self.assertEqual(c.r.sha(code),"ac04bff2929270f7712193c404a3231678facba77b1522c80d087b30a0cfbe83")
        self.assertEqual(c.r.sha(masks),"92abb088b3193b4aa08cd2706077305dc9aed533dc0e1314586f4b747c1da676")
        self.assertEqual(self.image[0x453006:0x45300C],bytes.fromhex("9008 5c004045"))
        self.assertEqual(self.image[0x451163:0x451169],bytes.fromhex("5c504045 eaea"))
        self.assertIn(bytes.fromhex("ad20d5 c95c26"),code[:80])  # Jump
        self.assertIn(bytes.fromhex("ad25d5 c95c26"),code[80:])  # Call
        for info in self.programs.values():
            for n,v in info["live"].items():
                op={"Monika":"4a06","Godwin":"4a30","Baron":"4afd","Loanne":"3b08"}[c.LIVE[n][0]]
                self.assertEqual(self.image[v["resume"]-2:v["resume"]],bytes.fromhex(op))

    def test_position_only(self):
        left=c.compile_events(self.parent,center=False)
        self.assertEqual(left[0x85A],self.programs[0x85A])
        self.assertEqual(left[0x859]["end"],0x421310)
        self.assertEqual(self.programs[0x859]["end"],0x421323)
        for center,edges in ((False,(57,94)),(True,(109,146))):
            _,_,lines=list(c.views("khalid",center))[-1]
            self.assertEqual(lines[0].strip(),"Hurrah!")
            xs={x+56 for x,y in latin.compose(lines[0],batch.FONT)[0]}
            self.assertEqual((min(xs),max(xs)),edges)

    def test_guarded_bases(self):
        self.assertEqual(c.r.sha(self.image),"fa34f3528e302201abadac810ba547b50ea4c103c4af06e1bf2c8b651ed32798")
        earlier=juniper_merge.build(self.row,tavern=True,align=True)
        self.assertEqual(c.compile_events(earlier),self.programs)
        self.assertEqual(c.r.sha(c.build(earlier)),"1ebd937739ed7de9c2afee7c1ffc5c9c08d5142bfeb0e039d54417ec7f5edb87")
        with self.assertRaises(ValueError):
            c.build(self.image)
