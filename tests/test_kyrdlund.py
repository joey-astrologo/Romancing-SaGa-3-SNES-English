import unittest
from tools import hickory as b

u,t=b.u,b.tests


class Kyrdlund(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_rescue_and_rats(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','versions','scripts','gates','pages','screens','pixels')],
                         [34,122,8,15,140,158,162650])
        cases=proof['samples']
        self.assertEqual(len(cases),18)
        for k,met in [('rescue',0),('known',1),('paul',2),('friends',3)]:
            self.assertEqual(cases[k]['requests'],['020','A41','022','A43','021' if met&2 else 'A45'])
            changes=[(0xf4ad,64,80)]
            if not met&1:
                changes.append((0xf4c1,met*16,met*16+16))
            self.assertEqual(cases[k]['changes'],changes)
        self.assertEqual(cases['rats']['beats'],['32','64','64','32'])
        self.assertEqual(cases['quiet']['beats'],[])

    def test_voices_and_nina(self):
        rows=[row for entries,_ in u.groups(self.before).values()for row in entries]
        lines={row['line']:row for row in rows}
        self.assertEqual(lines[44002,0x22]['en'],"I'm Nina.")
        self.assertEqual(lines[44002,0x20]['en'],"I'm just glad you're safe.")
        self.assertEqual([lines[43556,j]['source']for j in range(8)],list(u.CALLS))
        self.assertEqual([lines[36910,j]['source']for j in range(8)],[36947]*4+[36910]*4)
        for n in u.SHARED:
            self.assertEqual(lines[n,0]['roles'],range(4))

    def test_speech_skip(self):
        start,_=t.residents_check.bounds(self.cart,0xa41)
        data=bytearray(self.cart)
        data[start+6]-=1
        with self.assertRaisesRegex(ValueError,'Wrong speech skip'):
            t.directory(data)

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),56)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
