import unittest
from tools import kiwi as b,residents_check

u,t=b.u,b.tests


class Scrolls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_dialogue(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus')],
                         [34,69,14,5,103,59,64749,4])
        self.assertEqual(len(proof['samples']),30)
        self.assertEqual(proof['samples']['galaxy7']['changes'],[(0xf4cb,0,1),(0xf4fa,0,4)])
        self.assertEqual(proof['samples']['ake']['choices'],['0 2'])
        self.assertEqual(proof['samples']['villageno']['choices'],['1 2'])
        for k,_,a,z in b.comparisons():
            self.assertTrue((u.folder(self.before,k)/(a+'.png')).is_file(),(k,a))
            self.assertTrue((u.folder(self.cart,k)/(z+'.png')).is_file(),(k,z))

    def test_bad_voice_skip(self):
        group=u.groups(self.before)[0x9a0]
        pc,_=residents_check.bounds(self.cart,0x9a0)
        bad=bytearray(self.cart)
        bad[pc+len(group[0][0]['pre'])-1]+=1
        with self.assertRaisesRegex(ValueError,'speech skip'):
            u.voices.check_gates(bad,pc,group)

    def test_stammer(self):
        rows,_=u.groups(self.before)[0x722]
        row=rows[1]
        self.assertEqual(row['cues'],{1:b'\x2b\x20'})
        self.assertEqual(u.batch.width('I-I'),16)
        self.assertTrue(row['pages'][0][0].startswith('I-I '))
        bad=dict(row,cues={100:b'\x2b\x20'})
        with self.assertRaisesRegex(ValueError,'Cue outside'):
            u.town.compile_group(([bad],b''))

    def test_payments(self):
        for key,value in [('cargo',1175),('goods',2175),('reward',10000+175*65536)]:
            start=(175).to_bytes(336,'little').hex()
            after=value.to_bytes(336,'little').hex()
            t.payments(key,[start,after])
            with self.assertRaisesRegex(ValueError,'Delivery'):
                t.payments(key,[start,after[:-2]+'01'])

    def test_earlier_slots(self):
        for i,slot in u.REPLACE.items():
            a=0x410000+i*5
            self.assertEqual(self.before[a:a+5],slot)
            lo,k,hi=u.residents.event_direct.SLOT.unpack(slot)
            left,right=(k<<16)+lo,(k<<16)+hi
            self.assertEqual(self.before[left:right],self.cart[left:right])
            self.assertNotEqual(self.cart[a:a+5],slot)
