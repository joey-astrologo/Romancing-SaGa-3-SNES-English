"""Martial arts and wards in the shared Skills renderer."""
from collections import Counter
import unittest

from tools import ridge_build, tech_final as t, tech_more, vale_skills as v


class FinalSkills(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = v.compact(ridge_build.build()[1])[0]
        cls.image = v.apply(cls.base)

    def test_lookup_and_parent(self):
        self.assertEqual(t.r.sha(self.base),v.COMPRESSED)
        self.assertEqual(t.r.sha(self.image),"096093fd35869934dd7f627fcadc0c05b991c7806be4e3212ee0654005e4ddd8")
        edits = v.edits(self.base)
        self.assertTrue(all(p+len(data)<=q for (p,data),(q,_) in zip(edits,edits[1:])))
        self.assertEqual(self.image[0x2B0774:0x2B0777],bytes.fromhex("4c 98 ff"))
        self.assertEqual(self.image[0x2B0777:0x2B07CF],self.base[0x2B0777:0x2B07CF])
        self.assertEqual(self.image[0x2BF300:0x2BFF98],self.base[0x2BF300:0x2BFF98])
        self.assertEqual(self.image[0x50000:0x60000],self.base[0x50000:0x60000])
        self.assertEqual(sum(self.image)&65535,int.from_bytes(self.image[0xFFDE:0xFFE0],"little"))

    def test_every_strip_and_pixel(self):
        expected = sorted(t.entries(self.base),key=lambda row:row[1])
        self.assertEqual(len(expected),78)
        previous_masks,previous_rows = v.dictionary(self.base)
        masks,streams = dict(previous_masks),dict(previous_rows)
        def pointer(pos):
            addr=int.from_bytes(self.image[pos:pos+3],"little")-0xC00000
            self.assertTrue(0<=addr<len(self.image))
            return addr
        for i,(k,src,n,text) in enumerate(expected):
            pos = t.TABLE+8*i
            self.assertEqual(i<49,src<0x6000)
            self.assertEqual(self.image[pos:pos+3],src.to_bytes(2,"little")+bytes([n]))
            addr = pointer(pos+3)
            count,height = self.image[pos+6:pos+8]
            self.assertTrue(1<=count<=2*n)
            self.assertEqual(height,14)
            strips = []
            for j in range(count):
                p = pointer(addr+3*j)
                raw = self.image[p:p+height]
                self.assertEqual(masks.setdefault(raw,p),p)
                strips.append(raw)
            self.assertEqual(streams.setdefault(tuple(strips),addr),addr)
            pixels = {(x+1,y+1) for x in range(count*8) for y in range(height)
                      if strips[x//8][y]&(128>>(x%8))}
            ink,width = t.latin.compose(text,t.batch.FONT)
            self.assertEqual(ink,pixels,f"Missing pixels for {k} at {src:04X}")
            self.assertLessEqual(width,16*n)
        self.assertEqual(len(masks)-len(previous_masks),93)
        self.assertEqual(len(streams)-len(previous_rows),62)

    def test_equipped_slots_and_original_help(self):
        data = t.fields(self.base)
        self.assertEqual(sorted(set(data)-set(t.CONTROLS)),[*range(148,166),167,168,*range(220,249)])
        self.assertEqual(sorted(k for k,v in data.items() if k not in t.CONTROLS and len(v)>1),
                         list(range(151,166)))
        self.assertEqual(data[148][0][2],"Everfrost Crystal")
        self.assertEqual(data[159][0][2],"Reverse Slam")
        self.assertEqual(data[235][0][2],data[110][0][2])
        rows,calls,shots = t.expected(data)
        self.assertEqual((len(rows),len(calls),len(shots)),(329,98,63))
        self.assertEqual(Counter(k for key,page,k in shots),
                         Counter([*data,*(page[0] for page in t.PAGES)]))

    def test_all_native_menu_help_slots(self):
        skills = {}
        for module in (t.tech_list,tech_more,t.tech_next,t):
            skills.update(module.fields(self.image))
        spells = t.spell_list.fields(self.image)
        self.assertTrue(skills.keys().isdisjoint(spells))
        self.assertEqual((len(skills),len(spells)),(176,42))
        covered = {k for group in (skills,spells) for k,row in group.items() if len(row)>1}
        native = {k for k in range(256) if self.base[0x3E94C3+k]!=255}
        self.assertEqual(covered,native)
        self.assertEqual(len(covered),145)
        self.assertEqual([sum(len(row)-1 for row in group.values()) for group in (skills,spells)],
                         [183,69])

    def test_changed_parent_or_storage(self):
        for p in (0x3D2D88,0x3D3058,0x3D6B01,0x3E94C3+151,0x2B0774,0x2BFF98,t.TABLE):
            with self.subTest(pos=p), self.assertRaises(ValueError):
                altered = bytearray(self.base)
                altered[p] ^= 1
                v.edits(bytes(altered))
