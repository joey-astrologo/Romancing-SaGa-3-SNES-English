"""Local option guards, controller schedules and punctuation masks."""
import unittest
from unittest.mock import patch

from tools import juniper_names as n,rowan_build


class JuniperNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=n.juniper_tavern.expanded(rowan_build.build())

    def test_guard_mask_and_local_hooks(self):
        hooked=n.corrected(self.image)
        five=n.default_five(self.image)
        for trial,spans in ((hooked,[(0x6a26a,5),(0x4510b4,4),(0x455000,187)]),
                            (five,[(0x450100,192)])):
            out=bytearray(trial)
            for pos,amount in spans+[(0xffdc,4),(0x40ffdc,4)]:
                out[pos:pos+amount]=self.image[pos:pos+amount]
            self.assertEqual(out,self.image)
            with self.assertRaises(ValueError):
                n.corrected(trial)
        self.assertEqual(hooked[0x455047:0x45504b],self.image[0x4510b4:0x4510b8])
        self.assertEqual(n.r.sha(hooked[0x455000:0x4550bb]),"fb8009a0b9c9f935121945bda15599747b77f82a40c3d463e4d199fac1ca32b7")
        self.assertEqual(n.glyphs("Guard")|n.glyphs("Monika",35),n.glyphs("Guard Monika"))

    def test_live_cursor_sites(self):
        self.assertEqual(self.image[0x420005:0x420008],bytes.fromhex("4e01e8"))
        self.assertEqual(self.image[0x4204f7:0x4204fa],bytes.fromhex("4e01e8"))
        for pc,alt in ((0x420150,0x420186),(0x420798,0x4207af)):
            self.assertEqual(self.image[pc-2:pc+1],bytes.fromhex("4a064e"))
            self.assertEqual(alt,pc+3+self.image[pc+1])
            self.assertEqual(self.image[alt-1:alt+1],bytes.fromhex("e824"))
        self.assertEqual(self.image[0x420bdb:0x420bdf],bytes.fromhex("4a06e72c"))
        self.assertEqual(self.image[0x423103:0x423106],bytes.fromhex("4a0624"))

    def test_controller_entry(self):
        for hero,text in n.ROUTES:
            schedule,at=n.keys(hero,text)
            commands=[schedule[t] for t in sorted(schedule) if t>=570]
            self.assertEqual(commands.count(n.core.A),len(text))
            self.assertEqual(commands.count(0),n.HEROES[hero][2])
            self.assertLess(max(schedule)+3,at-10)
            self.assertLessEqual(len(n.name_entry.encode(text)),8)

    def test_fixed_guard_and_commas(self):
        for name in ("Luna","WWWWWWWW"):
            def expected(file,x,y,width):
                span=32 if name=="Luna" else 80
                if file.stem=="423167":
                    return n.glyphs("Guard "+name)
                if file.stem=="420bde":
                    return n.glyphs("of guarding")|n.glyphs(name+".",64)
                if file.stem=="420549":
                    return n.glyphs(name+",")|n.glyphs("I do not wish",span)
                if file.stem=="4206af":
                    return n.glyphs(name)|n.glyphs("further north to",span)
                return n.glyphs(name if file.stem=="4209e4" else name+",")
            with patch.object(n,"line_mask",side_effect=expected):
                self.assertEqual(len(n.monika(n.ROOT,name,True)),8)
                with self.assertRaises(ValueError):
                    n.monika(n.ROOT,name,False)

    def test_aligned_release(self):
        result=n.install(self.image,align=True)
        self.assertEqual(n.r.sha(result),n.ALIGNED)
        self.assertEqual(result[0x455047:0x45504b],bytes.fromhex("5cc087ef"))
        self.assertEqual(result[0x4550ba:0x4550be],bytes.fromhex("eaeaea6b"))
        with self.assertRaises(ValueError):
            n.install(result,align=True)

    def test_delete_materialized_english(self):
        from tools import party_names
        for hero,text in n.ROUTES:
            schedule,at=n.keys(hero,text,creation_delete=True)
            self.assertEqual(at,n.keys(hero,text)[1])
            commands=[schedule[t] for t in sorted(schedule) if t>=570]
            self.assertEqual(commands.count(0),len(party_names.NAMES[n.HEROES[hero][1]]))
            self.assertEqual(commands.count(n.core.A),len(text))
            self.assertLess(max(schedule)+3,at-10)
