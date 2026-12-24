"""Check the packed place tiles and the complete Field-to-Atlas change set."""
from contextlib import closing
import sqlite3
import struct
import unittest

from tempfile import TemporaryDirectory
from pathlib import Path

from tools import atlas_preview, atlas_build, batch, field_build, latin, latest, place_check, places
from tools import regression as r, shop_prompts, slot_check, storage


class AtlasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = field_build.build()
        cls.trial = atlas_build.build(cls.parent)
        cls.labels = places.names(cls.trial[1])

    def test_private_cartridge(self):
        rom,image,report,*_ = self.trial
        self.assertEqual(r.sha(image),"1a56d0ae87709776a48939e26496b4d5eb0e05f2c713092a002f7f3efb848256")
        patch = latest.ips(image,report["spans"])
        self.assertEqual(r.sha(patch),"c87dee14d77e07c93e291a030adf884878454bc95554eb8ff3137f253a83508d")
        self.assertEqual(latest.apply(rom,patch),image)
        self.assertEqual((len(self.trial[5]),report["passages"]),(1253,104))
        self.assertEqual(sum(size for _,size in report["script_gaps"]),4231)
        self.assertEqual(image[0x3D1DC0:0x3D27C0],rom[0x3D1DC0:0x3D27C0])

    def test_new_storage_and_isolation(self):
        rom,base,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            available = storage.runs(rom,storage.reserved(db,rom,report),minimum=8)
        for component in atlas_build.MODULES:
            control = atlas_build.control(self.parent,self.trial,component)
            for pos,data in component.edits(base):
                self.assertEqual(control[pos:pos+len(data)],base[pos:pos+len(data)])
                self.assertEqual(self.trial[1][pos:pos+len(data)],data)
                if len(data)>=8:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in available),hex(pos))

    def test_matching_and_widths(self):
        self.assertEqual(len(self.labels),94)
        self.assertEqual(r.sha("\n".join(self.labels).encode()),
                         "2ce6d513333c8fd760a91c853df558b34abe6c229118df6d3acbb5e2aba5166e")
        self.assertEqual([self.labels[i] for i in (57,59,80,93)],
                         ["Loanne Palace","Buné's Lair","Sinon Woodlands","Maximus's Base"])
        self.assertEqual(max((latin.compose(s,batch.FONT)[1],s) for s in self.labels),
                         (112,"Matriarch Mausoleum"))

    def test_decode_all_packed_tiles(self):
        _,image,*_ = self.trial
        table,tiles = places.pack(self.labels)
        self.assertEqual((len(table),len(tiles)),(3532,5624))
        for i,name in enumerate(self.labels):
            pos = struct.unpack_from("<H",image,places.TABLE+2*i)[0]
            if i==places.PALACE:
                self.assertEqual(pos,0)
                continue
            self.assertIn(pos,range(0x61bc,0x6100+len(table),2))
            row = bytearray()
            for _ in range(40):
                offset = struct.unpack_from("<H",image,0x220000+pos)[0]
                self.assertIn(offset,range(0,len(tiles),8))
                row.extend(image[places.TILES+offset:places.TILES+offset+8])
                pos += 2 if offset else 0
            self.assertEqual(row,shop_prompts.cell_data(name,10,1))

    def test_reader_guards(self):
        for pos in (0x529ED,0x226000,places.TABLE,places.TILES,*places.CALLS,0x3D1DC0,0x3D27BF):
            image = bytearray(self.parent[1])
            image[pos] ^= 1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                places.edits(image)

    def test_fallback_and_palette_corruption(self):
        original = bytearray(256*640)
        rows = original.copy()
        for i,name in enumerate(self.labels):
            rows[i*640:(i+1)*640:2] = shop_prompts.cell_data(name,10,1)
        original[57*640:58*640] = rows[57*640:58*640]
        place_check.verify_rows(original,rows,self.labels)
        for offset in (0,1,93*640+638,94*640,len(rows)-1):
            bad = rows.copy()
            bad[offset] ^= 1
            with self.subTest(offset=offset),self.assertRaises(ValueError):
                place_check.verify_rows(original,bad,self.labels)

    def test_preserve_creation_profile(self):
        # Timing changes here altered Khalid’s first forest encounters.
        for start,end in ((0x53411,0x53446),(0x5D209,0x5D62D)):
            self.assertEqual(self.trial[1][start:end],self.parent[1][start:end])

    def test_publish_beside_old_build_and_save(self):
        from unittest.mock import patch
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            old = Path(tmp)/"RS3-English-Field.sfc"
            save = Path(tmp)/"RS3-English-Atlas.srm"
            old.write_bytes(self.parent[1])
            save.write_bytes(b"existing")
            atlas_preview.publish(self.trial)
            self.assertEqual((Path(tmp)/atlas_preview.ROM).read_bytes(),self.trial[1])
            self.assertEqual(r.sha((Path(tmp)/atlas_preview.IPS).read_bytes()),self.trial[2]["ips"])
            self.assertEqual(old.read_bytes(),self.parent[1])
            self.assertEqual(save.read_bytes(),b"existing")

    def test_save_routes(self):
        cases = list(slot_check.matrix(("field","atlas")))
        self.assertEqual(len(cases),36)
        self.assertEqual({key for _,key,_,_ in cases},{"field","atlas","japanese"})
