import unittest
from tools import voyages as u,voyages_check as t,residents_check


class Voyages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups=u.groups(u.base.read())
        cls.cart=u.trial()

    def test_cart_and_choices(self):
        from tools import feverfew
        self.assertEqual(u.r.sha(self.cart),feverfew.SHA)
        proof=t.verify(self.cart,self.groups)
        samples=proof.pop('samples')
        self.assertEqual(len(samples),32)
        self.assertEqual(samples['depths']['choices'],['2 3','0 2','0 2','1 2'])
        self.assertEqual(samples['guest']['changes'],[])
        self.assertEqual(samples['gold']['changes'],[(0xf4b5,160,176)])
        self.assertEqual(proof,dict(records=121,events=55,pages=134,options=52,size=9499,
                                    blocks=1628,free73=2392,pixels=134885,captured_records=100,
                                    screens=85,menus=27))

    def test_recognition_jumps(self):
        a,b=residents_check.bounds(self.cart,0x767)
        raw=self.cart[a:b]
        self.assertEqual(raw[:8].hex(),'2c2a4d2833a9474e')
        female=9+raw[8]
        self.assertEqual(raw[female-2],78)
        both=female+raw[female-1]
        self.assertEqual(raw[both],36)
        for piece,line in [(raw[9:female-2],'Would you'),(raw[female:both],'Think you could'),
                           (raw[both+1:-1],'recognize him?')]:
            self.assertEqual(u.batch.decode(piece)[0],t.latin.compose(line,u.batch.FONT)[0])
        self.assertEqual(raw[-1],41)
        damaged=bytearray(self.cart)
        damaged[a+8]+=1
        with self.assertRaisesRegex(ValueError,'Wrong field control'):
            t.town.directory(bytes(damaged),self.groups)

    def test_control_and_width(self):
        records={v['line']:v for rows,_ in self.groups.values() for v in rows}
        for n,row in records.items():
            for page in row['pages']:
                for line in page:
                    self.assertLessEqual(u.batch.width(line),16*(row['width']-1),n)
        self.assertEqual(records[77793]['pages'],(('Current position:', 'Longitude ±0', 'Latitude -100'),))
        self.assertEqual(records[80674]['pre'][-3:],bytes.fromhex('294f40'))
        for n in (39792,39804):
            self.assertTrue(records[n]['pre'].endswith(u.residents.NEXT))
        self.assertIn('room? Too',records[80822]['en'])
        self.assertNotEqual(records[38281]['en'],records[38589]['en'])
        self.assertEqual(records[38281]['ja'],records[38589]['ja'])
