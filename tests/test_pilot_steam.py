"""The exact Steam pilot remains an isolated, reproducible ExHiROM experiment."""
import unittest

from tools import latest, pilot_steam as p


class PilotSteam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene,cls.messages=p.content()
        cls.plans=(p.plan(False),p.plan(True))

    def test_verbatim(self):
        for trial in self.plans:
            for n in p.IDS:
                pages=trial.layout[n]
                text=" ".join(s for s in self.messages[n] if not s.startswith("*"))
                self.assertEqual(" ".join(s for page in pages for s in page),text)
                self.assertNotIn("Loanne",text)
                self.assertNotIn("Julian",text)
                if trial.steam:
                    groups=[]
                    row=[]
                    for cell in self.messages[n]:
                        if cell=="*pause":
                            groups.append(" ".join(row))
                            row=[]
                        elif cell!="*newline":
                            row.append(cell)
                    if row:
                        groups.append(" ".join(row))
                    self.assertEqual(groups,[" ".join(page) for page in pages])
            self.assertEqual([d["dispatches"] for d in trial.page_info[:3]],[11,20,18])
            self.assertEqual([p.batch.width(s) for n,i in ((59803,0),(59803,3),(59818,2))
                              for s in (self.messages[n][i],)],[153,266,160])
            self.assertEqual(max(max(d["pixels"]) for d in trial.page_info),203)
            used=set("".join(row for page in trial.page_info for row in page["rows"]))
            self.assertEqual(used-p.batch.PILOT_FONT.keys(),{"P"})
        bad={**self.messages,59872:[*self.messages[59872],"*place $08"]}
        with self.assertRaises(ValueError):
            p.pages(bad,True)

    def test_control_preservation(self):
        for trial,expected in zip(self.plans,("85b0d80303ce2ec68f7fd954932cef91d134fec0680a185a4fd29b9a6e07e799",
                                              "629a1bb8b8d3f7954f7d0dc85d1c9188806573684b55ce93b11c4dd60defac4c")):
            self.assertEqual(p.r.sha(trial.data),expected)
            self.assertEqual(len(trial.data),1334+int(trial.steam))
            self.assertEqual(len(trial.checks),9)
            self.assertEqual(len(trial.shots),8+int(trial.steam))
            for src,dest,size in trial.checks:
                self.assertEqual(self.scene.data[src-p.OLD:src-p.OLD+size],trial.data[dest-p.DEST:dest-p.DEST+size])
            for name,pc in trial.shots.items():
                self.assertEqual(trial.data[pc-p.DEST],0x2b if name.startswith("59818") else 0x2c)
            for pc,raw in zip(trial.resumes,p.NAMES):
                self.assertEqual(trial.data[pc-p.DEST-2:pc-p.DEST],raw)
            self.assertEqual(trial.data[-3:],bytes.fromhex("32084c"))
            with self.assertRaises(ValueError):
                p.insert(bytes(4194304),trial)

    def test_private_readers(self):
        _,build=latest.pilot()
        image=bytearray(build[0])
        image[0x3a5b16:0x3a5b1a]=bytes.fromhex("5c90a3c6")
        for trial in self.plans:
            parts=dict(p.fragments(image,trial))
            self.assertEqual(sorted(parts),[0x425000,0x425700,0x425780,0x425800,0x425b10,0x425e20])
            limit=p.DEST
            for addr,data in sorted(parts.items()):
                self.assertTrue(limit<=addr<addr+len(data)<=0x426000)
                limit=addr+len(data)
            self.assertEqual(parts[0x425800][0x174:0x176],bytes.fromhex("4200"))
            self.assertEqual(parts[0x425800][0x17c:0x17e],bytes.fromhex("9c51"))
            self.assertEqual(len(parts[0x425e20]),16)
        image[0x3a5b31]^=1
        with self.assertRaises(ValueError):
            p.fragments(image,self.plans[0])
