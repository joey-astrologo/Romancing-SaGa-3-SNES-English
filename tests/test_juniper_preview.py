"""Full Steam tavern, keyboard repairs and private cartridge reproducibility."""
import struct
import unittest
from tools import creation_back as back, creation_delete as edit, creation_empty
from tools import juniper_preview as preview, juniper_forest as forest, juniper_tavern as tavern
from tools import latest, name_entry, party_names, regression as r, rowan_expansion


class JuniperPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row,cls.stage,cls.trial=preview.builds()

    def test_full_tavern_inside_the_original_space(self):
        data=tavern.plan()
        self.assertEqual(len(data.data),1335)
        self.assertEqual(self.trial[2]["tavern_steam"],[59803,59818,59872,59891])
        self.assertEqual(self.trial[2]["events"]["84A"],dict(start="FCE400",end="FCE937",size=1335))
        self.assertEqual(self.trial[1][0x3ce400:0x3ce937],data.data)
        self.assertEqual(self.trial[1][0x3ce937:0x3ce93d],self.row[1][0x3ce937:0x3ce93d])
        for address in (*data.resumes,*data.shots.values()):
            self.assertTrue(0xfce400<=address<0xfce937)
        with self.assertRaises(ValueError):
            tavern.install(self.trial[1])

    def test_ips_round_trip(self):
        original,image,audit=self.trial[:3]
        self.assertEqual(r.sha(image),preview.SHA)
        patch=latest.ips(image,audit["spans"])
        self.assertEqual(r.sha(patch),preview.PATCH)
        self.assertEqual(latest.apply(original,patch),image)
        self.assertEqual(len(image),0x400000)
        self.assertEqual(struct.unpack_from("<H",image,0xffde)[0],sum(image)&65535)
        self.assertEqual((len(self.trial[4]),len(self.trial[5])),(56,1773))

    def test_both_rom_sizes_change_only_erase_return_and_checksum(self):
        for original in (self.stage[1],rowan_expansion.relocate(self.row,align_miss=True)[0]):
            fixed=back.apply(edit.apply(original))
            if len(original)==0x400000:
                self.assertEqual(fixed,self.trial[1])
            else:
                self.assertEqual(r.sha(fixed),"3aa994d5fd8a7b2f3dc3686868b5a045e8731671669ff95f8f0dc2c37a39f6d6")
            restored=bytearray(fixed)
            for addr,size in ((back.CALL,5),(edit.cedar.CODE,77)):
                restored[addr:addr+size]=original[addr:addr+size]
            for pos in range(0xffdc,len(original),0x400000):
                total=sum(fixed)&65535
                self.assertEqual(struct.unpack_from("<HH",fixed,pos),(total^65535,total))
                restored[pos:pos+4]=original[pos:pos+4]
            self.assertEqual(restored,original)

    def test_wrong_tables_hooks_or_repeated_patch_fail(self):
        for addr in (0x3d1480,party_names.TABLE+63,edit.cedar.ERASE,edit.cedar.CODE,0x58ef6):
            altered=bytearray(self.stage[1])
            altered[addr]^=1
            with self.assertRaises(ValueError):
                edit.edits(altered)
        with self.assertRaises(ValueError):
            edit.edits(self.trial[1])

    def test_actor_identity_and_english_field_capacity(self):
        image=self.stage[1]
        for i,name in enumerate(edit.labels.ROUTES[:8]):
            actor=edit.labels.ACTORS[i]
            addr=party_names.TABLE+8*actor
            self.assertEqual(image[addr:addr+8],name_entry.encode(name.ljust(8)))
            self.assertGreaterEqual(len(name),len(image[0x3d1480+actor*8:0x3d1488+actor*8].rstrip(b"P")))
            self.assertEqual(creation_empty.expected(1430,name),(name[:-1],False,"A"))
            self.assertEqual(creation_empty.expected(1820+30*len(name),name),("",False,"A"))
            self.assertEqual(creation_empty.expected(2240,name),("Aa",False,"a"))
        code=name_entry.assemble("creation_delete")
        self.assertLessEqual(len(code),77)
        self.assertIn(bytes.fromhex("bf a0 29 c5"),code)
        self.assertIn(bytes.fromhex("df 80 14 fd"),code)

    def test_forest_compare_checks_scratch_bytes_and_combat(self):
        size=forest.SIZE
        a=bytearray(330*size)
        b=bytearray(a)
        for t in range(329):
            p=t*size+1282
            a[p:p+5]=bytes.fromhex("28e8fc3de9")
            b[p:p+5]=bytes.fromhex("04e7fc37e9")
        forest.compare(a,b,forest.FIRST)
        for offset in (0,1282,1286,1287,len(a)-1):
            b[offset]^=1
            with self.assertRaises(ValueError):
                forest.compare(a,b,forest.FIRST)
            b[offset]^=1
