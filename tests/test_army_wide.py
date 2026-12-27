import unittest
from tools import cowslip as c


class WideArmy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=c.w.trial()
        cls.long=c.w.plans(cls.cart)

    def test_unmodified_commands(self):
        self.assertEqual(c.r.sha(self.cart),c.SHA)
        bounds=slice(c.w.src.START,c.w.src.END)
        self.assertEqual(self.cart[bounds],c.base.read()[bounds])
        self.assertEqual(len(c.w.dispatch(0)),0x84f-0x811)

    def test_dma(self):
        total=0
        for i,pc,data in c.w.src.directory(self.cart):
            if i not in self.long:
                continue
            records,_=self.long[i]
            cursor=[(address,j%8==0)for run in c.w.src.runs(pc,data)for j,address in enumerate(run)]
            self.assertEqual(cursor,[(addr,short)for addr,*_,short in records])
            for addr,y,x,tile,n,mask,short in records:
                self.assertIn(y,(3,5,7,20))
                self.assertTrue(0<=x<=32-n and tile%16+n<=16 and tile+n<=0x180)
                self.assertEqual(len(mask),32*n)
                self.assertIn(n,(2,3))
                off=addr-c.w.src.DATA
                page=0x651200+2*(off>>8)
                def read(pos):
                    return int.from_bytes(self.cart[pos:pos+2],'little')
                table=0x650000+read(page)
                pos=0x65ffff-read(table+2*(off%256))
                self.assertEqual(self.cart[pos:pos+2],bytes([y,x]))
                self.assertEqual(read(pos+2),0x2100+tile)
                self.assertEqual(read(pos+4),0x6800+8*tile)
                art=0x7c0000+read(pos+6)
                self.assertEqual(read(pos+8),read(pos+6)+16*n)
                self.assertEqual(self.cart[art:art+len(mask)],mask)
                self.assertEqual(read(pos+10),2*n)
                self.assertEqual(read(pos+12),16*n)
                self.assertEqual(2*sum(read(pos+a)for a in (10,12,14)),74 if short else 136)
                total+=1
        self.assertEqual(total,634)

    def test_pauses(self):
        for i,opening in [(80,'Wh-what!?'),(126,'Looks like')]:
            _,lines=self.long[i]
            self.assertEqual(lines[0][0],opening)
            self.assertTrue(lines[1][0].startswith(opening+' '))
            self.assertEqual(lines[0][1],lines[1][1])
            self.assertLess(lines[0][3],lines[1][3])
        with self.assertRaises(ValueError):
            c.w.pause_lines(80,[['Wh-what!?']])

    def test_wrong_parent(self):
        broken=bytearray(c.base.read())
        broken[0x30811]^=1
        with self.assertRaises(ValueError):
            c.w.changes(broken)

    def test_replays(self):
        proof=c.verify(self.cart)
        self.assertEqual((proof['fixed'],proof['added']),(103,41))
        self.assertEqual(proof['expanded']+proof['wrapped']+proof['original'],205)
        self.assertEqual(sum(proof['samples'])+sum(proof['shared']),36260)
