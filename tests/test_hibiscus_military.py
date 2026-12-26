import unittest
from unittest.mock import patch

from tools import hibiscus_military as m,hibiscus_military_check as proof


class MilitaryResearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.parent()
        cls.native=m.native(cls.base)
        cls.info=m.event(cls.base)
        cls.cart=m.build(cls.base)

    def test_sources_and_storage(self):
        self.assertEqual(m.r.sha(self.cart),m.SHA)
        self.assertEqual(len(set(m.RECORDS)),22)
        self.assertNotIn(54385,m.RECORDS)
        self.assertEqual(m.first(0x92e),'Developed tactic: Info Leak L5.')
        self.assertEqual(m.first(0x92b),"Developed tactic: Smoke 'Em.")
        self.assertEqual(len(set(self.info['marks'])),462)
        self.assertEqual(len(self.info['events']),18)
        self.assertEqual(m.q.validate_layer(m.q.p.read(),self.base,self.info),2595)
        with patch.dict(m.AWARDS,{0x92e:(54385,'Info Leak L4.')}):
            with self.assertRaisesRegex(ValueError,'Steam source'):
                m.check_sources(self.native)

    def test_all_callers_and_control_bytes(self):
        from tools import event_rebuild
        users={int(e['id'],16)for e in event_rebuild.extract(m.r.rom_bytes(),extended=True)
               if any(code==0x32 and args and args[0]==0x930 for code,args,_ in e.get('ops',[]))}
        self.assertEqual(users,set(m.AWARDS))
        for n,(lo,hi)in self.info['events'].items():
            raw=self.native[n]
            new=self.cart[lo:hi]
            if n in m.AWARDS:
                ix=raw.index(m.h('4f40'))+2
                self.assertEqual(raw[:ix],new[:ix])
                self.assertEqual(new[-3:],m.h('320930'))
            elif n in m.PROPOSALS:
                self.assertEqual(new[self.info['positions'][n]-lo:],raw[raw.index(m.h('272a1e')):])
            elif n==0x930:
                self.assertEqual(new,raw[raw.index(m.h('2c37da')):])
            else:
                self.assertEqual(new[-5:],m.h('2b2032090f'))

    def test_occupied(self):
        for pc in (m.START,m.g.home.slot(0x92e),0x3c5f82,0x51a737,m.q.HOOK):
            damaged=bytearray(self.base)
            damaged[pc]^=1
            with patch.object(m,'PARENT',m.r.sha(damaged)):
                with self.assertRaises(ValueError):
                    m.event(damaged)

    def test_military_pairs(self):
        result=proof.verify()
        self.assertEqual((result['frames'],result['screens'],result['probes']),(43200,147,74184))
        entries=result['visits']
        self.assertEqual(len(entries),24)
        self.assertEqual(sum(v['charged']for v in entries),15*50000)
        self.assertEqual(sum(v['after']==49999 for v in entries),3)
        self.assertEqual(sum(v['award'] is not None for v in entries),13)
        self.assertEqual(result['disabled'],[54385])


if __name__=='__main__':
    unittest.main()
