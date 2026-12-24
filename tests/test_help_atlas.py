"""All 145 mapped native descriptions, including the unchanged opening loadout."""
from collections import Counter
import json
import unittest

from tools import help_atlas as atlas


class FullHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a=atlas.demo.OUT/"aligned.sfc"
        b=atlas.r.WORK/"rowan4/test.sfc"
        if a.is_file() and b.is_file():
            cls.aligned,cls.rowan=a.read_bytes(),b.read_bytes()
        else:
            from tools import rowan_build
            parent=rowan_build.build()
            cls.rowan=parent[1]
            cls.aligned=atlas.rx.relocate(parent,align_miss=True)[0]
        cls.root=atlas.OUT/"paired"
        cls.image=atlas.build(cls.aligned,cls.rowan)
        cls.rows=atlas.entries(cls.rowan)

    def test_exact_sources_and_balanced_turns(self):
        self.assertEqual(len(self.rows),145)
        self.assertEqual(Counter(len(pages) for row,pages in self.rows.values()),{1:61,2:84})
        self.assertEqual(Counter(len(row["lines"]) for row,pages in self.rows.values()),{2:61,3:48,4:36})
        for k,(row,pages) in self.rows.items():
            self.assertEqual(" ".join(row["lines"]),row["steam"])
            self.assertEqual(row["source"],f"skill_help:{k+1}")
            for line in row["lines"]:
                self.assertLessEqual(atlas.demo.helptext.width(line),208)
            if len(row["lines"])==3:
                self.assertEqual(pages[1][416:],bytes(416))
        self.assertEqual(self.rows[208][0]["lines"][2],"Also cures darkness at higher levels.")
        self.assertEqual(self.rows[48][0]["lines"][1],"Take the enemy's weapon")
        self.assertIn("]  Hit"," ".join(self.rows[111][0]["lines"]))
        self.assertTrue(self.rows[134][0]["lines"][-1].endswith(" "))

    def test_bank_and_table_integrity(self):
        table=self.image[0x456800:0x457000]
        starts=set()
        for k in range(256):
            record=table[8*k:8*k+8]
            if k not in self.rows:
                self.assertEqual(record,bytes(8))
                continue
            row,pages=self.rows[k]
            self.assertEqual(record[0],3 if k<170 else 4)
            self.assertEqual(record[1]+1,len(pages))
            for j in (0,1):
                ptr=int.from_bytes(record[2+3*j:5+3*j],"little")
                starts.add(ptr)
                bank=ptr>>16
                self.assertIn(bank,range(0x46,0x4d))
                self.assertGreaterEqual(ptr&65535,0x2000 if bank<0x48 else 0)
                self.assertLessEqual((ptr&65535)+832,0x8000)
                self.assertEqual(self.image[ptr:ptr+832],pages[min(j,len(pages)-1)])
        self.assertEqual(len(starts),229)
        self.assertTrue(all(x+832<=y for x,y in zip(sorted(starts),sorted(starts)[1:])))

    def test_restore_and_guard_every_change(self):
        out=bytearray(self.image)
        self.assertEqual(len(out),8*1024*1024)
        total=sum(out)&65535
        for p in (0xffdc,0x40ffdc):
            self.assertEqual(out[p:p+4],(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little"))
            out[p:p+4]=self.aligned[p:p+4]
        for p,old,new in atlas.HOOKS:
            slot=slice(p,p+len(new)//2)
            self.assertEqual(out[slot],bytes.fromhex(new))
            out[slot]=bytes.fromhex(old)
        for p,blob in atlas.parts(self.rowan):
            self.assertEqual(self.aligned[p:p+len(blob)],self.rowan[p-0x400000:p-0x400000+len(blob)])
            out[p:p+len(blob)]=self.aligned[p:p+len(blob)]
        self.assertEqual(out,self.aligned)
        with self.assertRaises(ValueError):
            atlas.build(self.image,self.rowan)

    def test_full_lists_and_initial_party(self):
        observed=[]
        for case,initial in (("skills",[15,17,110]),("spells",[191])):
            keys,seeds,visits,last=atlas.sweep(case,self.rows)
            self.assertEqual([k for t,k,s,assisted in visits if not assisted],initial)
            self.assertTrue(all(t<min(seeds) for t,k,s,assisted in visits if not assisted))
            observed.extend(k for t,k,s,assisted in visits if assisted)
            self.assertTrue(all(0<=s<8 and t+130<last for t,k,s,assisted in visits))
            self.assertTrue(all(t%30==0 for t in keys))
        self.assertEqual(sorted(observed),sorted(self.rows))

    def test_native_slot_and_edge_detection(self):
        ctl=atlas.originals(self.rowan)
        row,pages=self.rows[208]
        first=atlas.tilemap(row["budgets"])+b"".join(bytes((i,0)) for i in ctl[208])
        final=atlas.tilemap((13,13))+b"".join(bytes((i,0)) for i in pages[1])
        atlas.compare_visible(first,final,13812,208,2,self.rows,ctl)
        for byte in (26,110,len(final)-2):
            changed=bytearray(final)
            changed[byte]^=1
            with self.assertRaises(ValueError):
                atlas.compare_visible(first,changed,13812,208,2,self.rows,ctl)
        with self.assertRaises(ValueError):
            atlas.compare_visible(first,final,13811,208,1,self.rows,ctl)

    def test_mesen_all_entries(self):
        if not (self.root/"trial/race/skills/0/sha256.txt").exists():
            self.skipTest("Record private evidence with tools.help_atlas --capture")
        report=atlas.verify(self.root,self.aligned,self.rowan)
        groups=[v for v in report.values() if isinstance(v,dict)]
        self.assertEqual(sum(g["frames"] for g in groups),29874)
        self.assertEqual(sum(g["shots"] for g in groups),465)
        self.assertEqual(sum(len(g["turns"]) for g in groups),98)
        self.assertEqual([report["race/"+k]["cancel"] for k in ("spells","skills")],[14291,14312])
        if (self.root/"report.json").exists():
            self.assertEqual(json.loads(json.dumps(report)),json.loads((self.root/"report.json").read_text()))
