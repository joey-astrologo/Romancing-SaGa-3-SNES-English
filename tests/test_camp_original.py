"""Offline checks for the original-map camp replay."""
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import camp_original as c, camp_original_spacing as spacing


def frames(event,gate):
    info=c.literal.compile_events(c.r.rom_bytes())[event]
    markers=info["bits"]-({0x424b2e} if event=="856" else set())
    pcs=[info["start"]]+sorted([p-1 for p in markers]+info["waits"]*14)+[info["end"]]
    rows=[f"1 853 24F 560 216 {gate} 34D0 1 0 name data 1".split()]
    rows.extend(f'{i} {event} 24F 560 216 {pc:06X} {info["end"]&0xffff:04X} 1 0 name data 1'.split()
                for i,pc in enumerate(pcs,2))
    rows.append(f"999 {event} 24F 560 216 420D8B 0D9A 1 0 name data 0".split())
    return rows,info


class Departures(unittest.TestCase):
    def test_scoped_routes(self):
        self.assertEqual(set(c.WALKS),{(h,t) for h in ("ellen","sarah","monika") for t in ("Luna",c.WIDE)})
        with c.keyboard():
            self.assertTrue(c.names.english_keyboard(c.AFTER))
            self.assertFalse(c.names.english_keyboard(c.BEFORE))
        self.assertFalse(c.names.english_keyboard(c.AFTER))
        with self.assertRaises(ValueError):
            c.capture(None,b"unknown",b"unknown")

    def test_bad_gate_map_stack_and_return(self):
        for event,gate in (("855","4231AA"),("856","4231AF"),("857","4231A0")):
            rows,info=frames(event,gate)
            self.assertEqual(c.depart(rows,event,info),rows[1:-1])
            for at,index,value in ((0,5,"4231AB"),(2,2,"4C0"),(2,3,"561"),(3,11,"2"),(-1,6,"0D99")):
                changed=[v[:] for v in rows]
                changed[at][index]=value
                with self.assertRaises(ValueError):
                    c.depart(changed,event,info)

    def test_marker_and_pause(self):
        rows,info=frames("856","4231AF")
        for pc in (min(info["bits"])-1,info["waits"][-1]):
            j=next(i for i,v in enumerate(rows) if v[5]==f"{pc:06X}")
            with self.assertRaises(ValueError):
                c.depart(rows[:j]+rows[j+1:],"856",info)
        extra=rows[2][:]
        extra[5]="424B2D"
        with self.assertRaises(ValueError):
            c.depart(rows[:2]+[extra]+rows[2:],"856",info)

    def test_address_and_punctuation(self):
        for hero,text,label,width in (("ellen","Luna","Sarah.",32),("sarah","Luna","Luna!",27),
                                     ("sarah",c.WIDE,c.WIDE+"!",74),("monika",c.WIDE,"Brother.",43)):
            ink=c.names.glyphs(label)
            with patch.object(c.names,"line_mask",return_value=ink):
                self.assertEqual(c.final_name(Path("."),hero,text,dict(waits=[0])),(label,width))
                ink.remove(max(ink))
                with self.assertRaises(ValueError):
                    c.final_name(Path("."),hero,text,dict(waits=[0]))

    def test_spacing_preview(self):
        for name,right,width in (("Luna",33,8),(c.WIDE,81,9)):
            ink=c.names.glyphs(name)|c.names.glyphs("further north to",right-1)
            self.assertEqual(spacing.gap(ink,right),width)
            self.assertIn('width="5" height="1"',spacing.strip(ink,right,5,name))
            self.assertEqual(spacing.gap(ink,right),width)
            with self.assertRaises(ValueError):
                spacing.gap(ink,right-1)
