"""Ellen, Sarah and Monika at camp, live names and nested returns."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_rowan as camp, hazel_build, latest, regression as r, roster, rowan_alder


class CampRowan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = hazel_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)
        cls.compiled = camp.compile_events(cls.parent[0])

    def test_layout(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.parent[2:],self.snapshot)
        self.assertEqual(r.sha(image),"e974b48ab6f375f9db9b4e54f20aab31283e82fd7f99b553df85298917ed05f8")
        self.assertEqual(report["rowan_parent"],self.parent[2]["sha256"])
        self.assertEqual((len(rows),report["passages"],len(bits)),(56,130,1773))
        self.assertEqual(report["scripts"],self.parent[2]["scripts"]+497)
        self.assertEqual(report["used"],[8037,8179,8160])
        self.assertEqual(report["overflow_used"],[1525,65,911])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":520})
        self.assertEqual(report["script_gaps"][-1],("2F8B8F",177))
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(self.parent[4],rows[:-3])
        for n,a,b in self.parent[4]:
            self.assertEqual(image[a:b],self.parent[1][a:b])
        for n,a,b in rows[-3:]:
            self.assertEqual(image[a:b],bytes.fromhex(events[f"{n:03X}"]["copy"]))
        self.assertEqual(image[0x3C2A7A:0x3C2B6E],rom[0x3C2A7A:0x3C2B6E])

    def test_directory_and_markers(self):
        rom,image,_,_,rows,bits = self.trial
        mb = camp.mb
        self.assertEqual(camp.selector.verify(rom,image,rows,table=mb.TABLE),
                         dict(address="EDFC00",size=392,entries=56,lookups=3072,unchanged=3016))
        self.assertEqual(image[mb.INDEX:mb.INDEX+384],mb.index_rows(rows))
        self.assertEqual(image[mb.TABLE+392:mb.CODE],self.parent[1][mb.TABLE+392:mb.CODE])
        self.assertEqual(image[mb.BITMAP:mb.TABLE],self.parent[1][mb.BITMAP:mb.TABLE])
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+512],camp.nxt.bitmaps(bits)[1])
        self.assertEqual(len(bits-self.parent[5]),69)
        self.assertEqual(sum(0xEF8800<pc<=0xEF8E00 for pc in bits),117)
        self.assertEqual([len(d["bits"]) for d in self.compiled.values()],[18,38,13])
        self.assertEqual(set.union(*(d["bits"] for d in self.compiled.values())),bits-self.parent[5])

    def test_cursors_and_lookups(self):
        old = camp.hazel.cursor_map(self.parent)
        new = camp.cursor_map(self.trial)
        self.assertEqual(old,{k:v for k,v in new.items() if k not in camp.GATES})
        self.assertEqual([len(new[k]) for k in camp.GATES],[43,73,35])
        for k,source,dest,code in (("855",0xFC2AB7,0xEF8A19,"4A02"),("856",0xFC2B19,0xEF8AF9,"4A02"),
                                   ("857",0xFC2B61,0xEF8B80,"4AFC")):
            self.assertEqual(new[k][source],dest)
            pos = dest-camp.mb.BUS
            self.assertEqual(self.trial[1][pos:pos+2],bytes.fromhex(code))
            if k!="857":
                self.assertEqual(self.trial[1][pos+2:pos+5],bytes.fromhex("4E0252"))
                self.assertEqual(new[k][source+2],dest+4)
                self.assertEqual(new[k][source+3],dest+6)
        self.assertEqual(self.trial[1][0x2F756C:0x2F7580],bytes.fromhex("3336CC0857 3330CC0854 3331CC0855 3332CC0856"))

    def test_guard(self):
        image = self.trial[1]
        code,split = camp.assemble(0xEF88AC,0x2F892C)
        large,expanded = camp.assemble(0xEF88AC,0x2F892C,expanded=True)
        self.assertEqual((len(code),len(large)),(189,200))
        self.assertEqual(split[1:],expanded[1:])
        self.assertNotEqual(split[0],expanded[0])
        self.assertEqual(image[camp.guard.CODE:camp.guard.CODE+len(code)],code)
        for reader in (code,large):
            offset = reader.index(bytes.fromhex("c95408b0"))
            index = offset+5+reader[offset+4]
            self.assertEqual(reader[index:index+4],bytes.fromhex("5cbc86ef"))
        handler,masks = camp.handler(self.compiled)
        self.assertEqual(image[camp.CODE:camp.CODE+len(handler)],handler)
        self.assertEqual(image[camp.MASKS:camp.MASKS+len(masks)],masks)
        self.assertEqual(image[camp.KEYBOARD:camp.KEYBOARD+4],bytes.fromhex("5cc087ef"))

    def test_reject_bad_allocations(self):
        for pos in (camp.START,camp.CODE,camp.MASKS,camp.KEYBOARD,0x3A5A00,
                    camp.guard.CODE+48,0x2D9E00,camp.mb.TABLE+391,camp.mb.INDEX,camp.selector.CODE):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            base = self.parent[0],image,dict(self.parent[2],sha256=r.sha(image)),*self.parent[3:]
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                camp.build(base)

    def test_live_cases(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            # Compilation is independent of the name and cartridge size.
            with patch.object(camp,"compile_events",return_value=self.compiled):
                for key,(event,name) in camp.CASES.items():
                    info = self.compiled[event]
                    for label,cart in (("base",self.parent),("trial",self.trial)):
                        camp.replay(Path(tmp),key+"-"+label,cart,label=="trial")
                        env = runner.call_args.kwargs["env"]
                        self.assertEqual(env["RS_ROWAN_EVENT"],event)
                        pos = info["lookup" if label=="trial" else "original"]
                        self.assertEqual(env["RS_ROWAN_LOOKUP"],f"{pos:06X}")
                        self.assertEqual(env["RS_ROWAN_NAME"],name.ljust(8,b"P").hex() if name else "")
                        self.assertEqual(env["RS_RETURN"],"852")
                        self.assertEqual(Path(env["RS_BANK"]).name,"camp_rowan.lua")
                expanded = self.trial[0],self.trial[1]*2,*self.trial[2:]
                camp.replay(Path(tmp),"sarah-expanded",expanded,True)
                env = runner.call_args.kwargs["env"]
                self.assertEqual(env["RS_ROWAN_GATE"],"43757B")
                self.assertEqual(env["RS_ROWAN_LOOKUP"],"EF8AF9")

    def test_scroll_and_caption(self):
        rom,image,_,_,_,_ = self.trial
        info = self.compiled["856"]
        pos = info["moved"][0xFC2AFC]-camp.mb.BUS
        self.assertEqual(rom[0x3C2AFC],0x24)
        self.assertEqual(image[pos:pos+3],camp.prev.SKIP)
        self.assertEqual([(camp.batch.width(row)+15)//16 for row in camp.CHANCE],[7,9])
        self.assertEqual(camp.DRAFT[61412][1][2][1:],("I'll show Sis that","I can stand on my own!"))
        self.assertEqual(camp.DRAFT[61436][0][2],("Okay, Sis!",))
        for k,count in (("855",2),("856",3),("857",1)):
            info = self.compiled[k]
            waits = [v for pc,v in info["moved"].items() if pc<max(info["moved"]) and rom[pc-camp.mb.BUS]==0x2C]
            self.assertEqual(len(waits),count)
            self.assertTrue(all(image[pos-camp.mb.BUS]==0x2C for pos in waits))

    def test_shared_masks_and_punctuation(self):
        image = self.trial[1]
        for label,start,offset in (("Sarah.",0x3A5A00,0),("Sarah!",0x3A5A00,32),("Brother.",0x2D9E00,64)):
            count = 96 if label.startswith("Sarah") else 160
            part = image[start:start+count]+image[camp.MASKS+offset:camp.MASKS+offset+32]
            expected = camp.name_window.default_masks(label,camp.batch.FONT,3)
            self.assertEqual(part,expected[:count+32])
        self.assertEqual(image[0x2F8A1D:0x2F8A1F],bytes.fromhex("5290"))
        self.assertEqual(image[0x2F8AFD:0x2F8AFF],bytes.fromhex("5281"))

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for key in camp.CASES:
                for suffix in ("-base","-trial"):
                    folder = root/(key+suffix)
                    folder.mkdir()
                    for name in ("page30","page31","page32","short"):
                        (folder/(name+".png")).write_bytes(key.encode())
            camp.gallery(root)
            html = (root/"camp-rowan-review.html").read_text()
            for label in ("Hazel","Rowan"):
                self.assertEqual(html.count(f"<figcaption>{label}</figcaption>"),11)
            self.assertEqual(html.count("data:image/png;base64,"),22)

    def test_spacing(self):
        from tools import grant_check,latin
        for key,text in (("sarah","Sarah!"),("latin","Luna!"),("wide","WWWWWWWW!"),
                         ("ellen","Sarah."),("monika","Brother.")):
            top = 47 if key=="monika" else 31
            pixels = bytearray(256*224)
            ink,_ = latin.compose(text,camp.batch.FONT)
            for x,y in ink:
                pixels[(top+y)*256+96+x] = 1
            with patch.object(grant_check,"foreground",return_value=pixels):
                camp.verify_spacing(Path(),key)
                pixels[(top+10)*256+96+max(x for x,y in ink)-2] = 1
                with self.assertRaisesRegex(ValueError,"visible name"):
                    camp.verify_spacing(Path(),key)

    def test_alder_rescue(self):
        a = rowan_alder
        rom,base = self.trial[:2]
        edits = a.edits(base)
        trial = roster.combine(self.trial,edits,replacements=a.REPLACEMENTS)
        image = trial[1]
        self.assertEqual((a.START,a.STOP),(0x2D5C00,0x2D5D77))
        self.assertEqual(len(edits),9)
        # Each original slot belonged to a compressed battle tile stream.
        owners = set()
        pointers = [int.from_bytes(rom[i:i+3],"little")-camp.mb.BUS
                    for i in range(0x228000,0x228300,3)]
        for pos,n in a.SOURCES:
            self.assertEqual(image[pos:pos+n],rom[pos:pos+n])
            owners.add(next(i for i,(x,y) in enumerate(zip(pointers,pointers[1:]))
                            if x<=pos and pos+n<=y))
        self.assertEqual(owners,{0xB1,0xB2,0xDB,0xE0})
        self.assertEqual(image[0x2F86C9:0x2F86CD],bytes.fromhex("5c005ced"))
        self.assertEqual(image[0x06A311:0x06A315],bytes.fromhex("5c765ced"))
        self.assertEqual(image[a.START+48:a.START+51],bytes.fromhex("4c395c"))
        self.assertEqual(image[a.COPY+27:a.COPY+31],bytes.fromhex("bf0000ed"))
        for i,offset in enumerate((5,13,21)):
            self.assertEqual(image[a.COPY+offset:a.COPY+offset+3],
                             b"\xa2"+a.word(a.MASKS+64*i))
        self.assertEqual(image[a.MASKS:a.STOP],camp.name_window.default_masks("Julian.",camp.batch.FONT,3))
        self.assertEqual(image[a.MASKS-4:a.MASKS],bytes.fromhex("5c308def"))
        self.assertEqual(camp.cursor_map(self.trial),camp.cursor_map(trial))
        guard = image[camp.guard.CODE:camp.guard.CODE+189]
        cart = bytearray(image)
        self.assertEqual(a.redirect(cart,guard,trial),camp.assemble(0xEF88AC,0x2F892C,expanded=True)[0])
        self.assertEqual(cart[a.START:a.STOP],dict(a.edits(base,expanded=True))[a.START])
        self.assertEqual(cart[a.START+5:a.START+9],bytes.fromhex("5c490045"))
        self.assertEqual(cart[:a.START+6]+cart[a.START+9:],image[:a.START+6]+image[a.START+9:])
        with self.assertRaises(ValueError):
            a.redirect(cart,guard,trial)

    def test_alder_rescue_guards(self):
        a = rowan_alder
        for pos in (*a.REPLACEMENTS,a.START,a.STOP-1):
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                corrupt = bytearray(self.trial[1])
                corrupt[pos] ^= 1
                a.edits(corrupt)


if __name__=="__main__":
    unittest.main()
