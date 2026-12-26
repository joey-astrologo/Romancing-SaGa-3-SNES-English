import unittest
from tools import hibiscus_shadow as m,hibiscus_shadow_check as proof


class PalaceDoors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.j.read()
        cls.image=(m.PAIR/'test.sfc').read_bytes()
        cls.info=m.event(cls.base)
        cls.data=proof.verify()

    def test_composition_and_entries(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(self.info['fallback'],0x6b0a87)
        self.assertEqual(len(self.info['marks']),242)
        self.assertEqual(len(set(m.RECORDS)),14)
        self.assertEqual(set(self.info['events']),{0x454,0x455,0x456})
        self.assertEqual(set(self.info['redirected']),{0x452,0x453})
        for n,(pc,end,event,target,limit,lo,hi)in self.info['rows'].items():
            slot=m.g.home.slot(n)
            self.assertEqual(self.image[slot:slot+5],bytes(5))
            self.assertEqual((event,lo,hi),(n,0,0))
            self.assertEqual(self.image[0x3b0000+pc-1:0x3b0000+pc+1],m.h('4f5c'))
            self.assertEqual(self.image[0x4d0000+target:0x4d0000+target+2],m.h('4b00'))
        with self.assertRaisesRegex(ValueError,'Expected Jonquil'):
            m.event(self.image)

    def test_controls_and_waits(self):
        self.assertEqual(self.data['frames'],16621)
        self.assertEqual(self.data['screens'],[36,38])
        cases=self.data['visits']
        self.assertEqual(len(cases),12)
        self.assertEqual(cases['break']['writes'],{0xf01a:9})
        self.assertEqual(cases['order']['writes'],{0xf4e3:128})
        for n in ('break','order'):
            self.assertEqual(cases[n+'-cancel']['result'],cases[n+'-second']['result'])
            self.assertEqual(cases[n+'-cancel']['exit'],cases[n+'-second']['exit'])
        self.assertEqual(cases['break']['trial']['4D9DC1'][0],137149)
        self.assertEqual(cases['order']['trial']['4D9F37'],[137899,138001])
        self.assertEqual(cases['both']['writes'],cases['ryblov']['writes'])
        self.assertEqual(cases['both']['exit'],140188)
        self.assertEqual(cases['ryblov']['trial']['4D69D1'],[140047,140114])
        self.assertEqual(self.data['widths']['52578.1'],[102])
        self.assertEqual(self.data['widths']['52657.1'],[141,195])

    def test_rest_boundary(self):
        taps=self.data['boundary']
        self.assertEqual(len(taps),14)
        self.assertEqual(taps['137145'],[None,None])
        self.assertEqual(taps['137146'],[137787,None])
        self.assertEqual(taps['137151'],[137792,None])
        self.assertEqual(taps['137152'],[137794,137794])
        self.assertEqual(taps['137139'],[137800,137806])

    def test_guards_and_outpost(self):
        route=self.data['routing']
        self.assertEqual((route['bank'],route['selectors']),(74184,3072))
        self.assertEqual(route['guards'],dict(total=4713,original=3667,new=1046,hits=[0x452,0x453]))
        self.assertEqual((self.data['outpost']['frames'],self.data['outpost']['restored']),(15700,142578))

    def test_bluebell(self):
        from tools import bluebell as b
        image=b.read()
        root=b.FINAL/'shadow'
        result=proof.joined(root,image,b.SHA)
        self.assertEqual((result['visits'],result['samples'],result['screens']),(12,16621,38))
        self.assertEqual(result['widths'],self.data['widths'])
        self.assertEqual(proof.cpu.verify(root/'guard',image),self.data['routing']['guards'])
