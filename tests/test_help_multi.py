"""Private native help for six abilities, including both menu loops."""
import json
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory
import unittest

from tools import help_multi as multi


class MenuPaging(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a=multi.demo.OUT/"aligned.sfc"
        b=multi.r.WORK/"rowan4/test.sfc"
        if a.is_file() and b.is_file():
            cls.aligned,cls.rowan=a.read_bytes(),b.read_bytes()
        else:
            from tools import rowan_build
            parent=rowan_build.build()
            cls.rowan=parent[1]
            cls.aligned=multi.rx.relocate(parent,align_miss=True)[0]
        cls.image=multi.build(cls.aligned,cls.rowan)
        cls.root=multi.OUT/"paired"

    def test_closed_scope(self):
        trial=bytearray(self.image)
        total=sum(trial)&65535
        self.assertEqual(multi.r.sha(trial),multi.TRIAL)
        for p in (0xffdc,0x40ffdc):
            self.assertEqual(trial[p:p+4],(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little"))
            trial[p:p+4]=self.aligned[p:p+4]
        for p,old,new in multi.HOOKS:
            sl=slice(p,p+len(new)//2)
            self.assertEqual(trial[sl],bytes.fromhex(new))
            trial[sl]=bytes.fromhex(old)
        for start,size in ((0x456000,975),(0x456600,96),(0x460000,13376)):
            sl=slice(start,start+size)
            self.assertEqual(self.aligned[sl],self.rowan[start-0x400000:start-0x400000+size])
            trial[sl]=self.aligned[sl]
        self.assertEqual(trial,self.aligned)
        with self.assertRaisesRegex(ValueError,"Expected aligned Rowan"):
            multi.build(self.image,self.rowan)

    def test_native_pointers_ink_and_padding(self):
        pos=0
        records=multi.entries(self.rowan)
        self.assertEqual(set(records),{82,83,113,203,204,208})
        for i,(k,(row,fields,blob,lines)) in enumerate(records.items()):
            self.assertEqual(" ".join(lines),row["steam"])
            self.assertEqual(row["source"],f"skill_help:{k+1}")
            dual=int(k not in (113,204))
            self.assertEqual(len(lines),2+2*dual)
            (a,n,_),(b,m,_)=fields
            size=(n+m)*64
            actual=unpack_from("<BBBBHHHHHH",self.image,0x456600+16*i)
            self.assertEqual(actual,(k,n,m,dual,a,b,n*64,m*64,pos,pos+dual*size))
            p=0x460000+pos
            amount=(1+dual)*size
            self.assertEqual(self.image[p:p+amount:2],blob[size//2:])
            self.assertEqual(self.image[p+1:p+amount:2],bytes(amount//2))
            pos+=amount
        self.assertEqual(pos,13376)

    def test_turns_restart_for_new_actor(self):
        for name in multi.CASES:
            ids,visible=multi.scenario(name)
            case=Path(name).name
            start=multi.demo.ENTRY[case]
            self.assertEqual(visible[start+119][1:],(ids[0],1,120))
            self.assertEqual(visible[start+120][1:],(ids[0],2,1))
            self.assertEqual(visible[14640][1:],(ids[2],1,0))
            self.assertEqual(visible[multi.demo.RESUME[case]][1:],(ids[0],1,92))
            self.assertEqual(visible[multi.demo.REOPEN[case]],(visible[start][0]-1,ids[0],1,1))
            if name.startswith("race/"):
                self.assertEqual(visible[start+599][1:],(ids[0],1,120))
                self.assertNotIn(start+600,visible)
                self.assertEqual(visible[start+601][1:],(ids[1],1,1))

    def test_guard_shared_scratch_and_hidden_queue(self):
        with TemporaryDirectory() as temp:
            a,b=Path(temp)/"control",Path(temp)/"trial"
            a.mkdir()
            b.mkdir()
            (a/"audit.tsv").write_text("15630 clock 0 0\n15630 buffer 0 0 0\n")
            times=(13811,13931,14051,14171,14291,14980,15100,15431)
            ok="13359 initialize\n"+"".join(f"{t} upload 3bb0 1280\n" for t in times)
            ok+="15600 clear\n15601 initialize\n15630 clock 7102 0\n15630 buffer 10240 10240 0\n"
            (b/"audit.tsv").write_text(ok)
            self.assertEqual(multi.audit(a,b,"spells")["reads"],10240)
            for damaged in ("7102 0","10240 0","15600 clear","14980 upload"):
                (b/"audit.tsv").write_text(ok.replace(damaged,damaged+"1"))
                with self.assertRaises(ValueError):
                    multi.audit(a,b,"spells")

    def test_mesen_matrix(self):
        if not (self.root/"control/other/skills/0/sha256.txt").is_file():
            self.skipTest("Use tools.help_multi --capture to create the private replays")
        report=multi.verify(self.root,self.aligned,self.rowan)
        self.assertEqual(sum(report[name]["frames"] for name in multi.CASES),12066)
        self.assertEqual(sum(report[name]["shots"] for name in multi.CASES),501)
        self.assertEqual(sum(len(report[name]["turns"]) for name in multi.CASES),41)
        self.assertEqual(sum(report[name]["collision"] for name in multi.CASES),2)
        if (self.root/"report.json").is_file():
            self.assertEqual(json.loads(json.dumps(report)),json.loads((self.root/"report.json").read_text()))
