"""Guard both the earlier controller route and Flax's later second encounter."""
import json
import unittest

from tools import daphne_check as q, flax

u,x=q.u,q.x


class Daphne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=flax.read()
        cls.trial=x.compact(cls.base)

    def test_inputs(self):
        self.assertEqual(q.r.sha(self.trial),q.FINAL_SHA)
        self.assertEqual(len(x.compact_edits(self.base)),26)
        self.assertEqual(x.compact_edits(u.parent()),x.compact_edits(self.base))
        self.assertEqual(sum(x.PARAMS),sum(x.ALIGNED))
        self.assertEqual(x.PARAMS[:4],x.ALIGNED[:4])
        self.assertEqual(x.PARAMS[6],x.ALIGNED[6])
        for pc in (0x3d0e00,0x3d1180,0x3d1500,0x3d2c2a,0x686b54,0x68720e,0x6d5009,0x6da02a,
                   0x618d76,0x6d8700,0x19e51b,0x2d8880,0x6d8212):
            sample=bytearray(self.base)
            sample[pc]^=1
            with self.subTest(pc=hex(pc)),self.assertRaises(ValueError):
                x.guard(sample)
        for raw in ('22 11 81 6d','54 6b 68 22 20 58 6d','03 81 6d 13 81'):
            temp=bytearray(self.base)
            test=x.h(raw)
            temp[0x410000:0x410000+len(test)]=test
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                x.guard(temp)
        with self.assertRaises(ValueError):
            x.compact(self.trial)

    def test_index(self):
        before,after=[s[0x686b00:0x686d00]for s in (self.base,self.trial)]
        for k in range(0,512,2):
            old=int.from_bytes(before[k:k+2],'little')&32767
            new=int.from_bytes(after[k:k+2],'little')
            self.assertEqual(old,new&32767)
            self.assertEqual(bool(new&32768),k//2==0x2a)
        self.assertEqual(self.trial[0x68720e:0x687216],x.h('30 e8 aa 30 e5 ad 1b d5'))
        self.assertEqual(self.trial[0x6871f8:0x6871fc],x.h('5c 12 82 6d'))

    def test_coverage(self):
        self.assertEqual(len(set(q.ACTIVE)),11)
        self.assertEqual(set(k[3]for k in x.HEADERS),{0x154c})
        self.assertEqual([e[4]for e in x.SOURCES],['Kamaitachi','Firespit','Charl','Aim'])
        for title,(_,last,margin)in q.TITLES.items():
            ink,_=x.d.p.oc.c.points(title)
            self.assertEqual(last-max(i for i,j in ink)-33,margin)
        self.assertEqual(len(x.firespit()),352)
        self.assertEqual(q.NAME_PHASE[11:34],(0,)*23)
        self.assertEqual(q.DELAY['alt'],{})

    def check_proof(self,root,data,aligned):
        self.assertEqual(json.loads(json.dumps(data)),json.loads((root/'results.json').read_text()))
        self.assertEqual(q.gallery(root,compact=aligned),(root/'index.html').read_text())
        self.assertEqual(data['route']['fields'],169771)
        self.assertEqual(data['route']['cpu']['active'],[])
        self.assertEqual(data['undo']['cpu']['active'],[])
        self.assertEqual(data['undo']['visible'],481)
        self.assertEqual(data['battles']['frames']+data['undo']['frames'],11915)
        groups=('names','recruit',*q.DELAY)
        self.assertEqual(sum(data[k]['cases']for k in groups),111)
        self.assertEqual(sum(data[k]['matches']for k in groups),17)

    def test_earlier_route(self):
        b=u.parent()
        pilot=x.apply(b)
        self.assertEqual(q.r.sha(pilot),q.SHA)
        result=q.verify(u.FINAL,b,pilot)
        self.check_proof(u.FINAL,result,False)
        self.assertEqual(result['battles']['visible'],691)
        self.assertEqual(len(result['battles']['cpu']['active']),33)

    def test_flax(self):
        result=q.verify(q.FINAL,self.base,self.trial,*flax.cold_inputs(),pins=q.FINAL_PINS,compact=True)
        self.check_proof(q.FINAL,result,True)
        self.assertEqual(q.external(flax.FINAL,self.base)['artifacts'],122)
        self.assertEqual(len(result['battles']['cpu']['active']),9)
        self.assertEqual(result['battles']['visible'],sum(b-a+1 for a,b,_ in q.LATE))

    def test_unaligned_rejected(self):
        before=x.apply(self.base)
        self.assertEqual(q.r.sha(before),q.FLAX_SHA)
        with self.assertRaisesRegex(ValueError,'Unexpected CPU changes'):
            q.route(q.FLAX,(flax.SHA,q.FLAX_SHA),*flax.cold_inputs(),aligned=True)

    def test_branch_targets(self):
        for i in (3,10,17,36):
            pc=0x6d5a00+i
            delta=int.from_bytes(self.trial[pc+1:pc+2],'little',signed=True)
            landing=pc+2+delta
            self.assertEqual(self.trial[pc],0xd0)
            self.assertEqual(delta,(-21 if i==3 else 136-i-2))
            self.assertEqual(landing,0x6d59f0 if i==3 else 0x6d5a88)
            self.assertEqual(self.trial[landing:landing+4],x.h('5c3f91d8'))
        before=x.aligned(self.base)
        self.assertEqual(q.r.sha(before),q.ALIGNED_SHA)
        self.assertEqual(before[0x6d5a04],131)
        self.assertEqual(before,(q.ALIGNED/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Return recruit 1'):
            q.names(q.ALIGNED,(flax.SHA,q.ALIGNED_SHA),aligned=True)

    def test_flame(self):
        wide=x.corrected(self.base)
        self.assertEqual(q.r.sha(wide),'5bee8f083899f0973b33371862b08acff3a77579d8e3bff73788beaee1c33c5d')
        self.assertEqual(wide[0x6d8880:0x6d89e0],x.firespit())
        self.assertEqual(self.trial[0x6d8880:0x6d89e0],x.firespit(True))
        for off in (112,240,288,336):
            self.assertEqual(x.firespit(True)[off:off+16],bytes(16))
        for low,high in ((0,0xffdc),(0xffe0,0x40ffdc),(0x40ffe0,0x6d8880),(0x6d89e0,len(wide))):
            self.assertEqual(q.r.sha(wide[low:high]),q.r.sha(self.trial[low:high]))
