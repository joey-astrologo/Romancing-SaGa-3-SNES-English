"""Check the integrated 4 MiB rescue and its paired 8 MiB experiment."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import brook_storage, digits_rowan, forest_watch, hazel_build, latest, menu_residue
from tools import player_check, regression as r, relay_build, reward_rowan, rowan_build, rowan_expansion as expansion
from tools import rowan_audit, rowan_crowns, rowan_preview, rowan_rescue as rescue, script_progress, sprite_streams


class Rowan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=hazel_build.build()
        cls.trial=rowan_build.build(cls.parent)
        cls.cart,cls.spans,cls.moving=expansion.relocate(cls.trial)

    def test_composition(self):
        rom,image,report,events,rows,markers=self.trial
        self.assertEqual((r.sha(image),len(rows),len(markers)),(expansion.PARENT,56,1773))
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(report["passages"],130)
        keys=script_progress.translated(self.parent)
        new=script_progress.translated(self.trial)
        self.assertTrue(keys.items()<=new.items())
        self.assertEqual(set(new)-set(keys),{61373,61383,61412,61425,61436,61458})
        self.assertEqual({new[k] for k in set(new)-set(keys)},{0x855,0x856,0x857})
        self.assertTrue(set(rowan_preview.VERSIONS)<=set(player_check.PROPORTIONAL))
        digits=digits_rowan.apply(digits_rowan.control(self.parent,self.trial))
        self.assertEqual(rowan_crowns.apply(digits),image)
        self.assertEqual(rowan_crowns.control(image),digits)
        self.assertEqual(rowan_audit.audit(image),rowan_audit.audit(self.cart[:len(image)]))
        with self.assertRaisesRegex(ValueError,"Expected Hazel"):
            rowan_build.build(self.trial)

    def test_earlier_sprite_damage_and_full_recovery(self):
        rom,image=self.trial[:2]
        old=sprite_streams.audit(rom,self.parent[1],strict=False)
        self.assertEqual(set(old["changed"]),{"0D","AA","B1","B2","DB","E0","E1","E3"})
        result=sprite_streams.audit(rom,image)
        self.assertEqual(result["approved"],["5D","5F"])
        self.assertEqual((result["streams"],result["expanded"]),(256,180224))
        self.assertEqual(len(rescue.SOURCES),13)
        for pos,n in rescue.SOURCES:
            self.assertEqual(image[pos:pos+n],rom[pos:pos+n])
            self.assertNotEqual(self.parent[1][pos:pos+n],rom[pos:pos+n])
            self.assertEqual(self.cart[pos:pos+n],rom[pos:pos+n])
        self.assertEqual(self.cart[sprite_streams.TABLE:sprite_streams.END],
                         image[sprite_streams.TABLE:sprite_streams.END])
        with self.assertRaisesRegex(ValueError,"Unapproved sprite"):
            sprite_streams.audit(rom,self.parent[1])

    def test_resident_battle_code_and_copies(self):
        image=self.trial[1]
        offset=0x2d5d80
        for pos,length in rescue.BATTLE:
            self.assertEqual(image[offset:offset+length],self.parent[1][pos:pos+length])
            self.assertEqual(self.cart[offset:offset+length],image[offset:offset+length])
            offset+=length
        self.assertEqual(offset,0x2d5f2e)
        for src,length in (*rescue.BATTLE,*rescue.CALLERS):
            with self.subTest(src=src):
                changed=bytearray(self.parent[1])
                changed[src+length-1]^=1
                with self.assertRaisesRegex(ValueError,"forest or victory"):
                    rescue.battle_edits(changed)
        for old in ("5c8068e3","5c8477e3","5cc477e3","5cf0d4e3","5cb4cfe3"):
            self.assertNotIn(bytes.fromhex(old),b"".join(image[p:p+n] for p,n in rescue.CALLERS))
        self.assertEqual(image[0x3a5950:0x3a5959],bytes.fromhex("a2805da95f00547eed"))
        self.assertEqual(image[0x3a5983:0x3a598f],bytes.fromhex("a2e05da04084a95f00547eed"))

    def test_ed_exclusion_and_directory(self):
        rom,image,audit,events,rows,bits=self.trial
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=209,largest=88,spans=6,directory_slots=17,before_camp=0))
        self.assertEqual(len(expansion.exp.limits_for(expansion.layout_for(self.trial))),51)
        self.assertEqual((len(self.spans),len(self.moving)),(46,1592))
        self.assertEqual(sum(0xef8800<m<=0xef8e00 for m in bits),117)
        self.assertEqual(self.cart[rescue.START+5:rescue.START+9],bytes.fromhex("5c490045"))
        self.assertEqual(self.cart[rescue.START+9:rescue.END],image[rescue.START+9:rescue.END])
        self.assertFalse(any(set(self.spans)&{k} for k in range(0x854,0x858)))
        bad=(*self.trial[:-1],bits|{0xed5c01})
        with self.assertRaisesRegex(ValueError,"Marker in ED"):
            relay_build.capacity(bad)
        with self.assertRaisesRegex(ValueError,"Wrong Rowan"):
            expansion.layout_for(self.parent)
        bad=bytearray(image)
        bad[rescue.START+17]^=1
        with self.assertRaisesRegex(ValueError,"reserved ED space"):
            brook_storage.verify(Path("."),self.parent,(rom,bad,audit,events,rows,bits),brook_storage.HAZEL)

    def test_english_columns_survive_both_layouts(self):
        from tools import rowan_columns, skill_linden
        prior=rowan_columns.decode(self.parent[1])[0]
        self.assertEqual(len(prior),456)
        for cart in (self.trial[1],self.cart):
            self.assertEqual(rowan_columns.decode(cart)[0],prior)
            self.assertEqual(skill_linden.categories(cart),skill_linden.categories(self.trial[0]))
        image=bytearray(self.trial[1])
        image[0x3e38ff]=0xaa
        with self.assertRaisesRegex(ValueError,"Changed Skills data"):
            skill_linden.categories(image)

    def test_guard_original_assets_and_references(self):
        from tools import rowan_tables as rt
        rom,image=self.trial[:2]
        for a,b in rt.RESERVED[3:]:
            self.assertEqual(rom[a:b],image[a:b])
            self.assertEqual(rom[a:b],self.cart[a:b])
        for old,new,n,p in (*rt.ACTIONS,rt.REWARD):
            self.assertEqual(image[new:new+n],self.parent[1][old:old+n])
            self.assertEqual(self.cart[new:new+n],image[new:new+n])
            self.assertEqual(rom[old:old+n],image[old:old+n])
        self.assertEqual(image[rt.HOOK-1:rt.HOOK+3],b"\x5c"+rt.address(rt.TARGET))
        self.assertEqual(image[rt.TARGET:rt.TARGET+56],self.parent[1][rt.LOBO:rt.LOBO+56])
        for a,b in (rt.ENTRY,(rt.START,rt.END)):
            self.assertEqual(image[a:b],self.cart[a:b])
            for pos in (a+1,b):
                with self.assertRaisesRegex(ValueError,"Marker in ED"):
                    relay_build.capacity((*self.trial[:-1],self.trial[-1]|{0xc00000+pos}))

    def test_reject_modified_relay(self):
        from tools import rowan_wallet_relay as relay
        image=self.trial[1]
        relay.prior(image)
        for p,n in (*relay.SOURCES,*relay.DESTINATIONS,*relay.CALLERS):
            wrong=bytearray(image)
            wrong[p+n-1]^=1
            with self.assertRaises(ValueError):
                relay.prior(wrong)

    def test_forest_reads(self):
        rows=forest_watch.expected()
        self.assertEqual(len(rows),1362)
        for frame in (10424,12112):
            self.assertTrue({(frame,p) for p in range(0xe365db,0xe36606)}<=set(rows))
        for _,addr in rows:
            self.assertEqual(self.trial[1][addr-0xc00000],self.trial[0][addr-0xc00000])

    def test_ordinary_amount_source(self):
        base=self.parent[1]
        digits=reward_rowan.DIGITS
        for pos,data in reward_rowan.edits(base):
            self.assertEqual(self.trial[1][pos:pos+len(data)],data)
            wrong=bytearray(base)
            wrong[pos]^=1
            with self.assertRaises(ValueError):
                reward_rowan.apply(wrong)
        body=self.trial[1][digits:digits+138]
        self.assertIn(bytes.fromhex("a9d80938e501aae220bd0000"),body)
        self.assertNotIn(bytes.fromhex("bfd7097e"),body)
        self.assertEqual(self.trial[1][reward_rowan.SINGULAR+8:reward_rowan.SINGULAR+12],
                         bytes.fromhex("afd8097e"))

    def test_preserve_private_saves(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            dest=latest.DEST/rowan_preview.ROM
            save=dest.with_suffix(".srm")
            save.write_bytes(b"keep")
            rowan_preview.publish(self.trial)
            ips=(latest.DEST/rowan_preview.IPS).read_bytes()
            self.assertEqual(latest.apply(self.trial[0],ips),dest.read_bytes())
            self.assertEqual(dest.read_bytes(),self.trial[1])
            self.assertEqual(save.read_bytes(),b"keep")


class Residue(unittest.TestCase):
    def test_reject_changes_to_active_or_unwritten_rows(self):
        left,right=b"l"*1280,b"r"*1280
        for start in (640,1280):
            rows=[bytes(start)+p[start-640:] for p in (left,right)]
            menu_residue.compare(*rows,start,(left,right),"case")
            for side in (0,1):
                for pos in (0,start-1,start,1919):
                    broken=list(rows)
                    damaged=bytearray(rows[side])
                    damaged[pos]^=1
                    broken[side]=bytes(damaged)
                    with self.assertRaisesRegex(ValueError,"staging"):
                        menu_residue.compare(*broken,start,(left,right),"case")

    def test_only_first_three_draws_per_page(self):
        rows=["school 170","draw","C5D7A6 1","draw","C5D7A6 2","draw","C5D7A6 3"]
        calls=[(640*i,10) for i in range(3)]
        self.assertEqual(menu_residue.suffixes(rows,calls),{
            "1-before.bin":640,"1-after.bin":640,"2-before.bin":640,"2-after.bin":1280,"3-before.bin":1280})
        with self.assertRaises(ValueError):
            menu_residue.suffixes(rows,calls[::-1])
