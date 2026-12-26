"""Cassava to Vanguard. Full dialogue checks run against local recordings."""
import unittest
from tools import foxglove_vanguard_check as q

t,u=q.t,q.u


class Vanguard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_map_and_guards(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{0x5ec,0x5ed,0x617,*range(0x603,0x607),*range(0x608,0x610)})
        marks=set(self.info['marks'])
        self.assertEqual(len(marks),393)
        for n,(first,end)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(n)),(first&65535,0x73,end&65535))
            for pc in range(first,end+1):
                index,byte=divmod((pc-t.bank.FIRST)//8,2048)
                self.assertEqual(bool(self.cart[t.bank.TABLES[index]+byte]&(1<<(pc%8))),pc in marks)
        with self.assertRaisesRegex(ValueError,'Expected Cassava'):
            t.build(self.cart)
        for at in (*t.ACTORS.values(),0x3baa2b,0x3baa7a,0x3ba1f0):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.assertRaises(ValueError):
                t.source(bad)

    def test_choices_and_gates(self):
        for n in (0x5ee,0x5ef,0x5f1,0x607,0x610,0x611,0x612,0xadb,0xb34):
            p=t.f.slot(n)
            self.assertEqual(self.cart[p:p+5],self.base[p:p+5])
        waits=self.info['waits']
        for n,prefix in ((0x608,'3397230603'),(0x609,'3397230604'),(0x60a,'3397230605'),
                         (0x60c,'33972306044d'),(0x60f,'339a000610339a110611339a2206124d'),
                         (0x617,'34d9020adb4d'),(0x5ed,'4b014d3c0a01a34f300b04')):
            p=self.info['events'][n][0]
            self.assertEqual(self.cart[p:p+len(prefix)//2],t.h(prefix))
        self.assertEqual(self.cart[waits[77371,0]:waits[77371,0]+13],t.h('272a2a2f05ee05ef339d1105f1'))
        self.assertEqual([self.cart[waits[k,0]-1]for k in (77367,77369)],[0x24,0x24])

    def test_pacing(self):
        for line,count,unlock in ((78281,4,'350684'),(78303,1,'350488')):
            p=self.info['waits'][line,0]
            self.assertEqual(self.cart[p-count*3:p+3],t.h('4e0150')*count+t.h(unlock))
        for key in ('609','60B','60F'):
            a,b=[u.inputs(key,v)[1]for v in (False,True)]
            self.assertEqual(len(a),len(b))
            self.assertEqual([(i,j)for i,j in zip(a,b)if i!=j],[(255,8)]*3)

    def test_frame_comparisons(self):
        self.assertEqual(q.verify(),dict(pairs=26,ticks=59681,panels=29,marks=393,scripts=15,records=18))
        self.assertEqual((q.ROOT/'index.html').read_text(),q.gallery())

    def test_probes(self):
        self.assertEqual(q.probes(),dict(selectors=3072,probes=147912,hits=3174,prior=7069))
