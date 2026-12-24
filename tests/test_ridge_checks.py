"""Mikhail's last seven blocks and the disposable Skills storage trial."""
import unittest
from tools import compatibility, ridge_build, skill_strips as strips


class DeparturePrefix(unittest.TestCase):
    def test_requires_exact_order_and_marks(self):
        positions = [0xed6450,0xed6454,0xed6459,0xed645e,0xed6463,0xed6467,0xed646c]
        rows = [(6393+i,p,op,"852","00","40","01","040E",f"{i:04X}","0E" if i else "00")
                for i,(p,op) in enumerate(zip(positions,[80,81,82,84,84,86,87]))]
        markers = {n+1 for n in positions}
        self.assertEqual(compatibility.departure_prefix(rows,markers|{1}),markers)
        for bad in (rows[:-1],rows[::-1],rows*2,[(6394,*rows[0][1:])]+rows[1:]):
            with self.assertRaisesRegex(ValueError,"departure"):
                compatibility.departure_prefix(bad,markers)
        with self.assertRaisesRegex(ValueError,"departure"):
            compatibility.departure_prefix(rows,markers-{0xed6451})


class StripReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = ridge_build.build()[1]
        cls.cart,cls.info = strips.build(cls.base)

    def test_storage(self):
        self.assertEqual(self.info["sha256"],"70e4bf8e400cc9532677bd6608a591bf023e896ca4d91a404604f914a9103797")
        self.assertEqual(sum(self.cart)&65535,int.from_bytes(self.cart[0xffde:0xffe0],"little"))
        self.assertEqual((self.info["fields"],self.info["lists"],self.info["unique"]),(378,357,1211))
        self.assertEqual(self.info["original"]-self.info["free"],1211*14+3791*3)
        self.assertEqual(self.info["free"],21679)
        with self.assertRaisesRegex(ValueError,"Ridge"):
            strips.build(self.cart)

    def test_decode_every_record(self):
        def target(pos):
            return int.from_bytes(self.cart[pos:pos+3],"little")-0xc00000
        occupied = set()
        for rows,regions in strips.records(self.base):
            for start,data in regions:
                occupied.update(range(start,start+len(data)))
        used = set()
        for rows,_ in strips.records(self.base):
            for pos,expected in rows.items():
                self.assertEqual(self.cart[pos:pos+3],self.base[pos:pos+3])
                self.assertEqual(self.cart[pos+6:pos+8],self.base[pos+6:pos+8])
                addr = target(pos+3)
                used.update(range(addr,addr+3*len(expected)))
                for j,data in enumerate(expected):
                    p = target(addr+3*j)
                    used.update(range(p,p+14))
                    self.assertEqual(self.cart[p:p+14],data)
        self.assertTrue(used<=occupied)
        self.assertEqual(len(occupied-used),21679)
        self.assertTrue(all(self.cart[p]==255 for p in occupied-used))
