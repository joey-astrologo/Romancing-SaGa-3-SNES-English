import unittest
from tools import oregano_menu_awards as a


class ArmyAwards(unittest.TestCase):
    def test_attack_pool(self):
        self.assertEqual(a.POOL,[13,14,15,16,18,20,32,42,43,99,104])
        self.assertEqual(len(a.CASES),44)
        self.assertEqual(a.FORM[99][:3],(4,'攻撃の波陣','Atk Wave'))
        self.assertEqual(a.FORM[104][:3],(9,'疾風陣','Aero Wedge'))

    def test_terminal_columns(self):
        text='Withdraw Attack is'
        left=1+(98-a.m.latin.compose(text,a.m.batch.FONT)[1])//2
        dots={(x+left,y)for x,y in a.ink(text)}
        self.assertEqual((min(x for x,y in dots),max(x for x,y in dots)),(0,99))
        data=bytearray(256)
        a.strip(data,dots,0,7)
        check=set()
        for x in range(100):
            cell=min(6,x//14)
            bit=x-14*cell
            for y in range(14):
                k=a.m.glyph(cell)+(y//8)*128+8*(bit//8)+y%8
                if data[k]&(128>>(bit%8)):
                    check.add((x,y+1))
        self.assertEqual(check,dots)
        with self.assertRaises(ValueError):
            a.strip(data,{(100,1)},0,7)

    def test_guard(self):
        with self.assertRaises(ValueError):
            a.apply(bytes(0x800000))

    @unittest.skipUnless((a.p.ROOT/'candidate/test.sfc').exists(),'Local corrected trial')
    def test_messages(self):
        base=(a.p.ROOT/'candidate/test.sfc').read_bytes()
        image=a.apply(base)
        self.assertEqual(a.r.sha(image),a.SHA)
        self.assertEqual(image[0x30000:0x40000],base[0x30000:0x40000])
        self.assertEqual(image[0x2fd539:0x2fd600],base[0x2fd539:0x2fd600])
        self.assertEqual(image[0x3d0000:0x3e0000],base[0x3d0000:0x3e0000])
        for pos in (0x69a500,0x69a580):
            self.assertEqual(image[pos:pos+39],base[pos:pos+39])
            self.assertEqual(image[pos+38:pos+42],bytes.fromhex('38 21 01 24'))
            self.assertEqual(image[pos+42:pos+53],base[pos+42:pos+53])
        self.assertEqual(a.source(base)[18][3],'Withdraw Attack')
        self.assertEqual(a.apply(base,plain=False,system=False),base)

    @unittest.skipUnless((a.ROOT/'paired/trial/matrix/core.json').exists(),'Local army award replays')
    def test_campaign(self):
        base=(a.p.ROOT/'candidate/test.sfc').read_bytes()
        self.assertEqual(a.verify(a.ROOT/'paired',base,a.apply(base)),
                         dict(sha=a.SHA,assisted=10910,phase=3080,pictures=26,default=49130,luna=49701))
