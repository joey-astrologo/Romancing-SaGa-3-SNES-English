from collections import Counter
import unittest

from tools import (batch,cartridge,field_lettering as letters,menu_inventory,story_images,
                   translation_audit as audit,translation_sources as sources)


class FieldLettering(unittest.TestCase):
    def decode(self,*pieces):
        data=b''
        ops={}
        for piece in pieces:
            ops[len(data)]=True
            data+=piece
        return letters.decode(1,0,data,ops,[],[],Counter())

    def test_visible_ink_and_blank_advance(self):
        text="'s throne..."
        raw=bytes([254]+[128+batch.CODES[c] for c in text])
        self.assertEqual(batch.width('WWWWWWWW'+text),129)
        self.assertLessEqual(letters.template(0x909,0,raw,8)['ink'],128)
        with self.assertRaisesRegex(ValueError,'Clipped'):
            letters.template(0x909,0,raw,7)

    def test_repeated_letter(self):
        blobs=list(cartridge.encode_blocks('WWW',2,batch.FONT))
        self.assertEqual(self.decode(*blobs),'WWW')
        with self.assertRaisesRegex(ValueError,'continuation'):
            self.decode(blobs[0],bytes([blobs[1][0],130])+blobs[1][2:])
        with self.assertRaisesRegex(ValueError,'Truncated'):
            self.decode(blobs[0])

    def test_live_rows_require_one_binding_and_ordered_cells(self):
        with self.assertRaisesRegex(ValueError,'Invalid live'):
            letters.template(1,0,b'\xff\xff',10)
        with self.assertRaisesRegex(ValueError,'sequence'):
            self.decode(b'\x50\xff\xff',b'\x52\xff\xff')

    def test_bad_targets(self):
        with self.assertRaisesRegex(ValueError,'operand'):
            letters.validate_skips(7,b'\x4e\x01\x50\x81',{0:False,2:True})
        for test in [0x33,0x45]:
            with self.assertRaisesRegex(ValueError,'Misaligned'):
                letters.gates(1,bytes([test,1,2,80,128,128]),{0:False,3:True})

    def test_whitespace_only(self):
        self.assertEqual(sources.compact('Here⏸\n I am.'),'HereIam.')
        self.assertNotEqual(sources.compact("You receive"),sources.compact("You received"))
        self.assertNotEqual(sources.compact("I'm"),sources.compact("I’m"))


class BlackberryAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=audit.audit()

    def test_inventory(self):
        data=self.result
        self.assertEqual((data['checks']['assets'],data['checks']['army']),(96909,153))
        self.assertEqual(len(data['menus']['descriptions']),185)
        self.assertEqual(len(data['labels']),765)
        self.assertEqual(data['checks']['credits']['panels'],18)
        self.assertEqual(data['checks']['pools'],17)

    def test_ledger(self):
        rows={row['line']:row for row in self.result['rows']}
        self.assertEqual(len(rows),3022)
        self.assertEqual(rows[48473]['events'],['4BE'])
        self.assertEqual(rows[44002]['status'],'Joined text')
        self.assertEqual(rows[81749]['event'],'7A6')
        self.assertEqual(rows[81801]['event'],'7A6')
        self.assertIn(67502,rows[67464]['shared'])
        self.assertEqual({n for n,r in rows.items() if r['status']=='Logged correction'},{53373,53392,64869})
        self.assertFalse(set(self.result['summary'])&{'Inspect','Other script','Case or punctuation'})

    def test_live_rows(self):
        t=self.result['lettering']
        self.assertEqual(t['counts']['blocks'],68513)
        self.assertEqual(t['counts']['skips']+t['counts']['tests'],6047)
        self.assertEqual(Counter(row['kind'] for row in t['live']),{'Item':24,'Number':43,'Name':168})
        self.assertTrue(all(row['values']==255 for row in t['live'] if row['kind']=='Item'))
        self.assertEqual(sum(row['values'] for row in t['live']),7381)

    def test_stars_follow_the_reader(self):
        image=story_images.BLACKBERRY.read()
        start=menu_inventory.system_fidelity.creation_grove.STARS
        for offset in [start,start+1,start+1120,0x26e2ed]:
            cart=bytearray(image)
            cart[offset]^=1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError,'Menu asset mismatch'):
                menu_inventory.installed(bytes(cart))

    def test_wrong_ips(self):
        with self.assertRaisesRegex(ValueError,'identity'):
            audit.verify_patch(story_images.BLACKBERRY.read(),self.result['release']['build'],b'PATCH' + b'EOF')
