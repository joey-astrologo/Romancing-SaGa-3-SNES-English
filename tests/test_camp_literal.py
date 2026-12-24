"""Exact Steam 855–857 experiment in the expanded Juniper cartridge."""
from unittest.mock import patch
import unittest

from tools import camp_literal as c, juniper_checks, regression as r, rowan_build


class CampLiteral(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom=r.rom_bytes()
        cls.compiled=c.compile_events(cls.rom)

    def test_layout(self):
        pages=c.layout()
        self.assertEqual(c.source_pages(),{n:tuple(" ".join(rows) for rows in p) for n,p in pages.items()})
        self.assertEqual(list(pages),[61373,61383,61412,61425,61436,61458])
        self.assertEqual([len(p) for p in pages.values()],[3,1,4,1,1,1])
        self.assertEqual(pages[61383][0],("<Sigh> Come on,","Sarah."))
        self.assertEqual(pages[61412][0][0],"I knew it—I knew")
        self.assertEqual(pages[61425][0],("Let's go,","Sarah!"))
        self.assertEqual(pages[61458][0][-1],"Brother.")
        for parts in pages.values():
            for rows in parts:
                self.assertLessEqual(len(rows),3)
                for s in rows:
                    self.assertLessEqual(c.batch.width(s),128)
                    c.batch.pack(s,8)

    def test_code(self):
        events=self.compiled
        self.assertEqual([(info["start"],info["end"],info["lookup"],len(info["bits"]),len(info["waits"]))
                          for info in events.values()],
                         [(0x424900,0x4249DE,0x4249C9,35,4),(0x4249DE,0x424B51,0x424B29,66,5),
                          (0x424B51,0x424BC5,0x424BB9,15,1)])
        for event,info in events.items():
            data,start=info["data"],info["start"]
            self.assertTrue(all(data[p-start]==0x2C for p in info["waits"]))
            self.assertTrue(all(0x50<=data[p-start-1]<=0x5F for p in info["bits"]))
            offset=info["lookup"]-start
            if event=="857":
                self.assertEqual(data[offset:offset+3],bytes.fromhex("4afc2c"))
            else:
                self.assertEqual(data[offset:offset+4],bytes.fromhex("4a024e02"))
                self.assertIn(info["lookup"]+5,info["bits"])
        code=c.assemble(events)
        self.assertEqual(len(code),184)
        self.assertEqual(r.sha(code),"8216455e6fa498c09528549285e022a93559690a97e056cf9781acc39f113e19")

    def test_edited_names_and_scrolling(self):
        for key,width in (("sarah",3),("latin",2),("wide",5),("renamed",2),("custom",7)):
            pages=list(c.visible_rows(key))
            self.assertEqual([len(p) for p in pages],[2,3,3,3,2])
            self.assertEqual([p[0][1] for p in pages],[0,6,25,40,0])
            self.assertEqual(pages[-1][-1][2],width)
            self.assertEqual(bool(pages[-1][-1][3]),key in ("renamed","custom"))
        self.assertEqual(len(list(c.visible_rows("ellen"))),4)
        self.assertEqual(len(list(c.visible_rows("monika"))),1)

    def test_guardrails(self):
        with patch.object(c,"SOURCE",""),self.assertRaises(ValueError):
            c.source_pages()
        with patch.dict(c.BREAKS,{61383:((),)}),self.assertRaises(ValueError):
            c.compile_events(self.rom)
        with patch.object(c,"STOP",0x424BC4),self.assertRaises(ValueError):
            c.compile_events(self.rom)
        with self.assertRaises(ValueError):
            c.build(self.rom)

    def test_image(self):
        parent=juniper_checks.english(rowan_build.build(),mp=True)[0]
        image=c.build(parent)
        self.assertEqual(r.sha(parent),c.PARENT)
        self.assertEqual(r.sha(image),"2e4154634940c1a918428e159c2b84871d021d8a37a9ef1ed6f35e5365200d7e")
        self.assertEqual(image[0x424000:c.START],parent[0x424000:c.START])
        self.assertEqual(image[0x2F899E:0x2F8B8F],parent[0x2F899E:0x2F8B8F])
        for key,info in self.compiled.items():
            table=c.directory_trial.TABLE+c.event_direct.SLOT.size*int(key,16)
            self.assertEqual(c.event_direct.SLOT.unpack_from(image,table),
                             (info["start"]&65535,0x42,info["end"]&65535))
            self.assertEqual(image[info["start"]:info["end"]],info["data"])
            for p in info["bits"]:
                byte,bit=divmod((p-1)&65535,8)
                self.assertTrue(image[c.juniper_bank.BITMAP+byte]&(1<<bit))
        with self.assertRaises(ValueError):
            c.build(image)


if __name__=="__main__":
    unittest.main()
