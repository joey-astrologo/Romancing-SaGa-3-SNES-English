import unittest
from unittest.mock import patch
from tools import starflower as m,field_blocks as b
f=m.u


class Fusion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=f.trial()

    def test_build(self):
        self.assertEqual(m.r.sha(self.cart),m.SHA)
        old=f.base.read()
        self.assertEqual(self.cart[:0xffc0],old[:0xffc0])
        self.assertEqual(self.cart[0x10000:0x400000],old[0x10000:0x400000])
        self.assertEqual(len({i for ids in f.LINES.values()for i in ids}),25)
        self.assertEqual([k for k in range(3072) if self.cart[0x410002+5*k]!=old[0x410002+5*k]],list(f.LINES))

    def test_mesen(self):
        proof=m.tests.verify(self.cart)
        self.assertEqual(proof['foreground'],69248)
        self.assertEqual([proof['routes'][k]['grant'] for k in f.CASES],[32,16,8,4,0,0,0,0])

    def test_matching(self):
        with patch.dict(f.CHARTS,{69130:f.CHARTS[69206]}):
            with self.assertRaisesRegex(ValueError,'Fusion English'):
                f.scripts(self.cart)
        with patch.dict(f.LESSONS,{69155:(('Deals damage.',),)}):
            with self.assertRaisesRegex(ValueError,'Fusion English'):
                f.scripts(self.cart)
        damaged=bytearray(self.cart)
        damaged[0x3c78c5]^=1
        with self.assertRaisesRegex(ValueError,'Fusion original'):
            f.scripts(damaged)

    def test_teaching_code(self):
        scripts=f.scripts(self.cart)
        for i,(pc,award) in enumerate(zip([0x3c77b4,0x3c783a,0x3c78c3,0x3c7950],['b082','b081','b188','b184'])):
            data=scripts[0x990+i].data
            self.assertEqual(data[:33],self.cart[pc:pc+33])
            self.assertEqual(data[20:23],bytes.fromhex('35'+award))
            self.assertEqual(data.count(f.PANEL),1)
            self.assertTrue(data.endswith(f.CLOSE))

    def test_explicit_newline(self):
        s=b.Script()
        line=f.LESSONS[69193][0][1]
        self.assertEqual(b.batch.width(line),201)
        s.rows([line,'in the Power Raise formation.'],14,4)
        self.assertEqual(s.data[s.marks[13]-1],0x24)
        s=b.Script()
        s.rows([f.TOPICS[1],f.TOPICS[2]],11,10,menu=True)
        self.assertEqual(s.data[s.marks[11]-1],0x26)
        self.assertNotIn(0x24,s.data)
        with self.assertRaisesRegex(ValueError,'scroll'):
            b.Script().rows([line],13,1)

    def test_reject_collision(self):
        with self.assertRaisesRegex(ValueError,'Existing selector'):
            b.edits(self.cart,{0x985:f.scripts(self.cart)[0x985]})

    def test_award_drift(self):
        logs=[m.r.read_trace(f.folder(c,'2'))for c in (f.base.read(),self.cart)]
        bad=[(n,k,'0F 00E0 0000' if k=='done' else v)for n,k,v in logs[1]]
        with self.assertRaisesRegex(ValueError,'Fusion branch'):
            m.tests.route(logs[0],bad,'2')

    def test_chart_loss(self):
        im=m.tests.image(f.folder(self.cart,'2')/'page4.png')
        im.paste((0,0,0),(64,143,92,159))
        with self.assertRaisesRegex(ValueError,'Fusion lettering'):
            m.tests.ink(im,f.CHARTS[69171],16,111,128)
