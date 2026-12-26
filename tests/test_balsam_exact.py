"""Seven-cell off-target timing on the Thomas and cave input routes."""
import json
import unittest

from tools import balsam_exact as e, balsam_check as c, balsam_ten as t, tamarind


class BalsamExact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=e.b.parent.read()
        cls.image=e.apply(cls.base)

    def test_build(self):
        e.b.free(e.r.rom_bytes(),areas=e.AREAS)
        self.assertEqual(e.r.sha(self.image),e.SHA)
        self.assertEqual((e.ROOT/'test.sfc').read_bytes(),self.image)
        self.assertEqual(e.r.sha(e.apply(tamarind.read())),
                         '07a109526f5cabce8c8c591a6b771637523cac6ef1f09ca83add6d41d6420e24')
        old=e.b.aligned(self.base)
        self.assertEqual(e.r.sha(old),e.b.ALIGNED_SHA)
        self.assertEqual(self.base[0x2d7180:0x2d71b5],self.image[0x2d7180:0x2d71b5])
        self.assertEqual(self.image[0x68c700:0x68c790],old[0x68c700:0x68c790])

    def test_reject_storage_conflicts(self):
        for off in (0,66,119):
            image=bytearray(self.base)
            image[0x7f4000:0x7f4003]=(0xed7048+off).to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Pointer'):
                e.apply(bytes(image))
        bad=bytearray(self.base)
        bad[0x2d70be]^=1
        with self.assertRaises(ValueError):
            e.apply(bytes(bad))

    def test_gate(self):
        code=dict(e.edits(self.base))[0x2d7048]
        self.assertEqual(len(code),87)
        self.assertEqual(code[62:],self.base[0x2a0f66:0x2a0f7f])
        for at,target in ((0,62),(7,40),(12,22),(25,48),(30,58)):
            self.assertIn(code[at],(0xd0,0xf0))
            self.assertEqual(at+2+code[at+1],target)
        for at,op in [(18,'5c010fea'),(36,'5c00de5b'),(44,'5c220fea'),(54,'5ca0655b'),(58,'5c709b68')]:
            self.assertEqual(code[at:at+4],e.h(op))

    def test_rejected_timing(self):
        paths=[e.PROOF/side for side in ('base','trial')]
        logs=[(p/'field.tsv').read_bytes().splitlines()for p in paths]
        self.assertEqual([int(data[0].split()[0])for data in logs],[51982,51982])
        for col,first in ((13,56296),(12,58500),(9,58521)):
            self.assertEqual(next(int(x.split()[0])for x,y in zip(*logs)
                                  if x.split()[col]!=y.split()[col]),first)
        clocks=[(e.PROOF/'clock'/side/'bow/draw.tsv').read_text().splitlines()[1].split()
                for side in ('base','trial')]
        self.assertEqual(clocks[0][1:3],['FEAADA','FD0498'])
        self.assertEqual(int(clocks[1][12])-int(clocks[0][12]),10)
        with self.assertRaises(ValueError):
            e.thomas(e.THOMAS,e.b.aligned(self.base))

    def test_mandatory_thomas(self):
        self.assertEqual(e.thomas(e.THOMAS,self.image),137415)
        self.assertEqual(e.seven(e.SEVEN,(e.b.parent.SHA,e.SHA)),dict(requests=7,translated=1,exact_prior=6))

    def test_diagnostic(self):
        result=e.diagnostic()
        self.assertEqual(result['strike'],318)
        with self.assertRaisesRegex(ValueError,'Unexpected CPU phase'):
            e.verify(e.ROOT,self.base,self.image,long=e.THOMAS,earlier=True,seven_root=e.SEVEN)

    def test_repaired(self):
        trial=t.apply(self.base)
        self.assertEqual(t.r.sha(trial),t.SHA)
        self.assertEqual(t.r.sha(t.apply(tamarind.read())),
                         '385ebdeb65f59c9ee5ee2d692c799a6478b30354866841486e27710432e239f9')
        before,after=[dict(v.edits(self.base))for v in (e,t)]
        self.assertEqual(before.keys(),after.keys())
        self.assertEqual([k for k in before if before[k]!=after[k]],[0x689b80])
        self.assertEqual(after[0x689b80][14:],before[0x689b80][7:])
        self.assertEqual(t.e.thomas(t.THOMAS,trial),137415)
        self.assertEqual(t.extended(t.ROOT/'extended',trial),(66609,60))
        self.assertEqual(t.e.seven(t.ROOT/'seven',(e.b.parent.SHA,t.SHA))['exact_prior'],6)

    def test_aligned_evidence(self):
        result=t.verify(t.ROOT,self.base,t.apply(self.base),long=t.THOMAS,earlier=True)
        self.assertEqual((len(result['prior']),result['video'],result['changed']),(11,1643,461))
        self.assertEqual(result['probes']['initial']['clock_shifts'],{k:[6,-2]for k in c.ACTIVE})
        self.assertEqual(result,json.loads((t.ROOT/'results.json').read_bytes()))
        self.assertEqual(t.render(t.ROOT,result),(t.ROOT/'index.html').read_text())
