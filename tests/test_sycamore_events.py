"""Selector coverage for the menu, including the nominal padding."""
import unittest
from tools import sycamore_events as t, sycamore_profile_fixed as profile

JUNIPER=t.r.ROOT/'build/latest-build/RS3-English-Juniper.sfc'


class Journal(unittest.TestCase):
    def test_guard(self):
        with self.assertRaisesRegex(ValueError,'MiB'):
            t.apply(b'')

    @unittest.skipUnless(JUNIPER.exists(),'Requires standard Juniper')
    def test_standard_dictionary(self):
        a=JUNIPER.read_bytes()
        self.assertEqual(t.r.sha(a),t.JUNIPER)
        b=t.apply(a)
        self.assertEqual(t.r.sha(b),'dca88422335106fa7f6188bb6ce89d400d983aabc36f47530dab8e0e3dbbbe1e')
        self.assertEqual(t.verify_dictionary(a,b),dict(records=456,columns=1304,selector=123))
        self.assertEqual(t.edits(a)[:2],[(0x38ff68,bytes.fromhex('e2fffd')),
                                            (0x39e0af,bytes.fromhex('f0fffd'))])
        self.assertEqual([(p,len(v)) for p,v in t.edits(a)[2:]],[(0x3dfdb5,14),(0x3dffe5,25)])
        self.assertEqual(b[t.COLUMN:t.END],bytes([255])*12)
        self.assertEqual(b[0x3dfffe:0x3e0000],b'\xff\xff')
        self.assertEqual(b[0x57a6a:0x57cbc],a[0x57a6a:0x57cbc])
        with self.assertRaisesRegex(ValueError,'columns'):
            t.apply(b)

    @unittest.skipUnless(JUNIPER.exists(),'Requires standard Juniper')
    def test_slots_and_corruption(self):
        old=JUNIPER.read_bytes()
        new=t.apply(old)
        # Opening progress has character flag zero set and Godwin active.
        flags=bytearray(128)
        flags[0]=0x10
        flags[0x40]=2
        self.assertEqual(t.select(old,flags),bytes.fromhex('00010d0d'))
        self.assertEqual(t.select(new,flags),bytes.fromhex('0001'))
        flags[0xce//2]=0x10
        self.assertEqual(t.select(new,flags),bytes.fromhex('00010d0d'))
        self.assertEqual(t.select(old,flags),bytes.fromhex('00010d0d0d0d'))
        for adr in (0x3dfffd,0x3dfdb5,0x57b51,0x39e0af):
            tampered=bytearray(old)
            tampered[adr]^=1
            with self.assertRaises(ValueError):
                t.edits(bytes(tampered))

    @unittest.skipUnless(JUNIPER.exists() and (t.r.WORK/'rs3.sqlite').exists(),'Requires archive')
    def test_label_sources(self):
        rows=t.labels(JUNIPER.read_bytes())
        self.assertEqual(len(rows),36)
        self.assertFalse(any(matches for i,label,matches in rows))
        self.assertEqual(rows[13][1],'マクシムスを追う')

    def _verify(self,folder,a):
        result=t.verify(t.ROOT/folder,a,t.apply(a))
        self.assertEqual(result,dict(records=456,columns=1304,selector=123,states=1331,
                                     scroll_states=2011,rows=18,shots=27,party=14))

    @unittest.skipUnless((t.ROOT/'juniper-full/many/image.sha256').exists(),'Requires Juniper journal')
    def test_standard_routes(self):
        self._verify('juniper-full',JUNIPER.read_bytes())

    @unittest.skipUnless((t.ROOT/'profile-full/many/image.sha256').exists(),'Requires expanded journal')
    def test_expanded_routes(self):
        a=profile.apply(profile.first.cart())
        b=t.apply(a)
        self.assertEqual(t.r.sha(b),'c7b87bb2ea32518e5d43b345daf94ef27b4782db5b46a6232806c6cff6d06d29')
        self.assertEqual(b[0xffdc:0xffe0],b[0x40ffdc:0x40ffe0])
        self._verify('profile-full',a)

    @unittest.skipUnless((t.r.WORK/'chestnut/joined/journal/many/image.sha256').exists(),'Requires Chestnut recordings')
    def test_joined(self):
        d=t.r.WORK/'chestnut/joined'
        image=(d/'test.sfc').read_bytes()
        self.assertEqual(t.r.sha(image),'f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5')
        result=t.verify_joined(d,image)
        self.assertEqual(len(result['profile']['routes']),34)
        self.assertEqual(result['journal']['shots'],27)

    @unittest.skipUnless((t.ROOT/'gear/image.sha256').exists(),'Requires Equipment reader recording')
    def test_equipment_readers(self):
        self.assertEqual(t.verify_equipment(t.ROOT/'gear',profile.apply(profile.first.cart())),(22,8))

    @unittest.skipUnless((t.r.WORK/'chestnut/restored/journal/many/image.sha256').exists(),'Requires restored pair')
    def test_restored(self):
        d=t.r.WORK/'chestnut/restored'
        image=(d/'test.sfc').read_bytes()
        self.assertEqual(t.r.sha(image),'435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a')
        result=t.verify_joined(d,image)
        self.assertEqual(len(result['profile']['routes']),34)
        self.assertEqual(result['journal']['shots'],27)

    @unittest.skipUnless(JUNIPER.exists(),'Requires standard Juniper')
    def test_condition_table(self):
        from collections import defaultdict
        table=t.apply(JUNIPER.read_bytes())[t.TABLE:t.END]
        self.assertEqual(len(table),3*41)
        cases=defaultdict(list)
        for i in range(37):
            nibble,condition,row=table[3*i:3*i+3]
            low,high=condition>>4,condition&15
            self.assertLessEqual(low,high)
            cases[nibble].append((low,high,row))
        self.assertEqual(len(cases),18)
        self.assertEqual({record[-1] for rows in cases.values() for record in rows},set(range(36)))
        for rows in cases.values():
            for n in range(16):
                self.assertLessEqual(sum(lo<=n<=hi for lo,hi,_ in rows),1)
        self.assertEqual(table[111:],b'\xff'*12)
