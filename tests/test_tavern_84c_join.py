"""Actor alternatives and selector timing in the combined Sinon trial."""
import unittest
from unittest.mock import patch

from tools import tavern_84c_join as j


def trace(pcs, event="84C"):
    return [[str(i),event,"250","96","464",f"{pc:06X}"] for i,pc in enumerate(pcs)]


class JoinedArrival(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=j.r.WORK/"elm-tests/trial.sfc"
        if path.exists():
            cls.base=path.read_bytes()
        else:
            from tools import elm_preview
            cls.base=elm_preview.builds()[-1]
        cls.image=j.inventory_heading.combine(cls.base,j.PROTOTYPE)
        cls.info=j.arrival.compile_events(cls.base)

    def test_prototype(self):
        j.guard(self.base,self.image)
        with self.assertRaises(ValueError):
            j.guard(self.base,j.inventory_heading.combine(self.base,"Items"))
        with self.assertRaises(ValueError):
            j.guard(self.base,j.arrival.build_pager(self.base))
        with self.assertRaises(ValueError):
            j.guard(self.image,self.image)
        self.assertEqual(set(j.ADDITIONAL+j.REFERENCE),set(j.arrival.HEROES))
        self.assertEqual(set(j.ADVANCE),set(j.arrival.HEROES))
        self.assertEqual(j.arrival.TEXTS,("","Luna","WWWWWWWW","W","WW"))
        self.assertEqual(sum(map(len,j.ADVANCE.values())),30)

    def test_actor_jumps(self):
        for line,gate in tuple(j.GATES.items()):
            with patch.dict(j.GATES,{line:gate},clear=True):
                for translated,image in enumerate((self.base,self.image)):
                    pc=gate[translated]
                    for hero,(_,slot,_) in j.arrival.tavern.ROUTES.items():
                        if line==60682 and hero=="monika":
                            self.assertEqual(j.branch_samples([],image,hero,translated),{})
                            with self.assertRaises(ValueError):
                                j.branch_samples(trace([pc]),image,hero,translated)
                            continue
                        if line==60703 and hero=="monika":
                            rows=trace([pc,0x53161f if translated else 0xfc23e7])
                            rows[1][1]="84D"
                        else:
                            dest=pc+(3 if gate[2]==slot else 5)
                            pcs=[pc,dest]
                            if image[dest]==0x4e:
                                pcs.append(dest+2+image[dest+1])
                            rows=trace(pcs)
                        self.assertEqual(j.branch_samples(rows,image,hero,translated),{line:0})
                        rows[-1][5]="000000"
                        with self.assertRaises(ValueError):
                            j.branch_samples(rows,image,hero,translated)

    def test_layout_ticks(self):
        count=0
        for hero,text in j.arrival.cases():
            active=j.arrival.expected(self.info,hero,text)
            pcs=[]
            for _,head,long,short,end in self.info["choices"].values():
                for dest in {head+5,long,short}:
                    if dest in active:
                        pcs.extend((head,dest))
            rows=trace(pcs)
            times=j.name_branches(rows,self.info,hero,text)
            count+=len(times)
            self.assertEqual(len(times)*2,len(rows))
            rows[1][0]="2"
            with self.assertRaises(ValueError):
                j.name_branches(rows,self.info,hero,text)
            rows[1][0]="1"
            rows[1][5]="000000"
            with self.assertRaises(ValueError):
                j.name_branches(rows,self.info,hero,text)
        self.assertEqual(count,295)


if __name__=="__main__":
    unittest.main()
