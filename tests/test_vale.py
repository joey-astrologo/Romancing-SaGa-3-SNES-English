"""End-to-end checks for the first production use of the shared Skills reader."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import creation_vale, latest, regression as r, relay_build, ridge_build
from tools import skill_strips, storage, vale_build, vale_preview, vale_skills


class ValeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = ridge_build.build()
        cls.trial = vale_build.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,_,events,markers = self.trial
        self.assertEqual(r.sha(image),"381ac2dc34062c5226988eacc4999bf2d47b5b94b13fb538f81afb4e372bbd5f")
        self.assertEqual((len(image),len(rom)),(4194304,4194304))
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual((report["passages"],len(events),len(markers)),(110,52,1392))
        self.assertEqual(relay_build.capacity(self.trial)["bytes"],3652)
        self.assertEqual(report["compression"],dict(sha256=vale_skills.COMPRESSED,fields=378,
                         lists=357,unique=1211,original=50006,reserved=2509,free=19170,largest=3176))
        self.assertEqual(report["added_skills"],dict(fields=78,lists=62,columns=93,bytes=3777,free=15393))

    def test_previous_graphics(self):
        image = self.trial[1]
        masks,streams = vale_skills.dictionary(image)
        for rows,_ in skill_strips.records(self.parent[1]):
            for pos,expected in rows.items():
                self.assertEqual(image[pos:pos+3],self.parent[1][pos:pos+3])
                self.assertEqual(image[pos+6:pos+8],self.parent[1][pos+6:pos+8])
                address = int.from_bytes(image[pos+3:pos+6],"little")-0xc00000
                self.assertEqual(address,streams[tuple(expected)])
                for j,column in enumerate(expected):
                    p = address+j*3
                    self.assertEqual(int.from_bytes(image[p:p+3],"little"),0xc00000+masks[column])

    def test_startup_data(self):
        rom,image,report,*_ = self.trial
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            free = storage.runs(rom,storage.reserved(db,rom,report),minimum=1)
        for a,b in (*storage.STARTUP,storage.ROOM_4C0):
            self.assertEqual(image[a:b],rom[a:b])
            self.assertFalse(any(x<b and a<y for x,y in free))
        for a,b in storage.STARTUP:
            self.assertNotEqual(self.parent[1][a:b],rom[a:b])

    def test_independent_controls(self):
        for module in (creation_vale,vale_skills):
            control = vale_build.control(self.parent,self.trial,module)
            self.assertNotEqual(control,self.trial[1])
            self.assertEqual(module.apply(control),self.trial[1])

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = (Path(tmp)/vale_preview.ROM).with_suffix(".srm")
            save.write_bytes(b"playtest")
            vale_preview.publish(self.trial)
            ips = (Path(tmp)/vale_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"e4d5186a614f446e3b85aca524f10e09c1faa7d3fb5f65faeb68dbf517175097")
            self.assertEqual(latest.apply(self.trial[0],ips),self.trial[1])
            self.assertEqual(save.read_bytes(),b"playtest")
