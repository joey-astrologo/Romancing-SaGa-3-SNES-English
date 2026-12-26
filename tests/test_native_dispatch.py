import unittest
from tools import azalea_routes as a


class NativeDispatch(unittest.TestCase):
    def setUp(self):
        self.ref = a.evidence(a.REFERENCE, a.cumin.SHA)
        self.ref['markers4d/routes.bin'] = b'0' * 65536
        self.batch = dict(events={0x915:(0x4de800,0x4de835)},
                          redirected={0x959:(0x4deb80,0x4dec65)}, marks=[0x4deb8b,0x4de820])

    def test_dormant_entry_keeps_native_address(self):
        after,count = a.expected(self.ref,[self.batch])
        def table(data):
            return data['selector/lookups.tsv'].splitlines()
        self.assertEqual(count,1)
        self.assertEqual(table(after)[0x959],table(self.ref)[0x959])
        self.assertEqual(table(after)[0x915].split()[1],b'4D')
        self.assertEqual([i for i,b in enumerate(after['markers4d/routes.bin'])if b==49],[0xe820,0xeb8b])

    def test_bedroom_and_bedside(self):
        info = dict(events={0x561:(0x4db558,0x4db917)},
                    redirected={0x452:(0x4d9d58,0x4d9df0),0x453:(0x4d9df1,0x4d9e15)},
                    marks=[0x4db558,0x4d9d62,0x4d9e00])
        updated,count = a.expected(self.ref,[info])
        self.assertEqual(count,1)
        before,after = [data['selector/lookups.tsv'].splitlines() for data in (self.ref,updated)]
        self.assertEqual(before[0x452:0x454],after[0x452:0x454])
        self.assertEqual(before[0x561].split()[1],b'43')
        self.assertEqual(after[0x561].split()[1],b'4D')
        self.assertEqual(updated['markers43/routes.bin'],self.ref['markers43/routes.bin'])
        with self.assertRaisesRegex(ValueError,'Invalid native dispatch'):
            a.expected(self.ref,[dict(info,redirected={0x454:(0x4d9d58,0x4d9e15)})])

    def test_reject_ambiguous_or_invalid_callers(self):
        for n,span in [(0x915,(0x4deb80,0x4dec65)),(0x959,(0x4de815,0x4dec65)),
                       (0x959,(0x422728,0x422730)),(0x959,(0x4deb8c,0x4dec65))]:
            with self.subTest(n=n,span=span),self.assertRaises(ValueError):
                a.expected(self.ref,[dict(self.batch,redirected={n:span})])
        with self.assertRaises(ValueError):
            a.expected(self.ref,[self.batch,dict(events={0x959:(0x4dc010,0x4dc060)},marks=[])])
