from unittest import TestCase, skipUnless
from unittest.mock import patch

from tools import tarragon_show as c, tarragon_show_check as q

SOLO='bfaf8ec37b99661dbdc49e9403af1ed151644f62783fc662e403ec0c45e4667c'
JOINED='a96601e8aa284019d4a9c9eb2de746a2693199719f1bbb6d7889aa0699e4c999'


class Text(TestCase):
    def test_width(self):
        self.assertEqual([len(v)for v in c.LINES],[3,2,2,2,2,2,2,3])
        self.assertEqual(max(c.a.batch.width(s)for v in c.LINES for s in v),104)

    @skipUnless((c.r.WORK/'rs3.sqlite').exists(),'Requires local dialogue')
    def test_roles(self):
        c.source()
        for k in range(8):
            lines=list(c.LINES)
            lines[k]=lines[(k+1)%8]
            with self.subTest(role=c.NAMES[k]),patch.object(c,'LINES',lines),self.assertRaisesRegex(ValueError,'Steam words'):
                c.source()


@skipUnless((c.t.t.FINAL/'test.sfc').exists(),'Requires local Tarragon')
class Trial(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.t.images()[2]
        cls.trial=c.build(cls.base)

    def test_scripts(self):
        self.assertEqual(c.r.sha(self.trial),SOLO)
        info=c.event(self.base)
        self.assertEqual(info['events'],{0x902:(0x53d468,0x53d495),0xbc5:(0x53d496,0x53d68e),0xbc6:(0x53d68f,0x53d6ba)})
        for n,(lo,hi)in info['events'].items():
            self.assertEqual(c.a.event_direct.SLOT.unpack_from(self.trial,c.slot(n)),(lo&65535,0x53,hi&65535))
            self.assertEqual(self.trial[hi],0)
        self.assertEqual(self.trial[0x53d468:0x53d495],
                         self.base[0x3c56a6:0x3c56be]+b'\x0b\xc5'+self.base[0x3c56c8:0x3c56db])
        self.assertEqual(self.trial[0x53d000:c.START],self.base[0x53d000:c.START])
        self.assertEqual(self.trial[c.STOP:0x53df00],self.base[c.STOP:0x53df00])
        self.assertEqual(self.trial[0x67a9bf:0x67ab60],self.base[0x67a9bf:0x67ab60])
        self.assertEqual(self.trial[c.LIMIT:c.LIMIT+4],bytes.fromhex('bad696d3'))
        marks=[v for v in range(c.START,c.STOP)if self.trial[c.t.cry.marker(v)]&1<<(v%8)]
        self.assertEqual(marks,info['marks'])
        self.assertEqual(len(marks),107)
        self.assertEqual(sorted(x for values in info['roles'].values()for x in values),marks)

    def test_guards(self):
        for pos in (c.START,c.STOP-1,c.START-0x400000,c.BIT-1,c.BIT,c.END,c.LIMIT,c.LIMIT+2,
                    0x67a206,c.slot(0x413),*(c.slot(n)for n in c.NATIVE),*(l for l,h in c.NATIVE.values())):
            altered=bytearray(self.base)
            altered[pos]^=1
            with self.subTest(byte=hex(pos)),self.assertRaises(ValueError):
                c.guard(altered)
        for patch_at,replacement in ((c.slot(0x903),bytes.fromhex('80d45383d4')),
                                     (0x694040,bytes.fromhex('22 88 d4 53')),
                                     (0x694040,bytes.fromhex('bf 70 a9 67'))):
            altered=bytearray(self.base)
            altered[patch_at:patch_at+len(replacement)]=replacement
            with self.subTest(data=replacement),self.assertRaises(ValueError):
                c.guard(altered)

    @skipUnless((c.ROOT/'ordered/results.json').exists(),'Requires local scene captures')
    def test_assisted_inn(self):
        folder=c.ROOT/'ordered'
        report=q.verify(folder,self.base,self.trial)
        self.assertEqual(report['probe'],229379)
        self.assertEqual(sum(v['pictures'] for v in report['cases'].values()),90)
        self.assertEqual([report['cases'][k]['pixels']for k in c.NAMES],[1223,839,808,552,789,763,702,1143])
        self.assertEqual([v['ready'][1]-v['ready'][0] for v in report['cases'].values() if v['delta']],[5,2])
        checks=q.verify_edges(folder,self.base,self.trial)
        self.assertEqual({k:v['first_press']for k,v in checks.items()},
                         dict(Katarina=[22861,22861],Monika=[22861,22863],Julian=[22859,22864]))

    @skipUnless((c.ROOT/'coriander/results.json').exists(),'Requires local Coriander captures')
    def test_second_image(self):
        from tools import coriander
        base=coriander.read()
        trial=c.build(base)
        self.assertEqual(c.r.sha(trial),JOINED)
        self.assertEqual(c.event(self.base)['edits'],c.event(base)['edits'])
        report=q.verify(c.ROOT/'coriander',base,trial,reference=coriander.FINAL)
        self.assertEqual(report['cases']['Katarina']['ready'],(22860,22860))
        for side in ('control','trial'):
            for mode in q.MODES:
                d=c.ROOT/'ordered'/side/mode
                for f in ('field.tsv','reply.png'):
                    self.assertEqual((d/f).read_bytes(),(c.ROOT/'coriander'/side/mode/f).read_bytes())
