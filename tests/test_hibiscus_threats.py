import unittest
from unittest.mock import patch

from tools import hibiscus_threats as m, hibiscus_threats_check as proof


class CrisisReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.v.read()
        cls.info=m.event(cls.base)
        cls.cart=m.build(cls.base)

    def test_sources_and_fit(self):
        self.assertEqual(m.r.sha(self.cart),m.SHA)
        self.assertEqual(len(set(m.RECORDS)),19)
        self.assertEqual(len(self.info['events']),6)
        self.assertEqual(len(set(self.info['marks'])),409)
        self.assertEqual(m.q.validate_layer(m.q.p.read(),self.base,self.info),2212)
        self.assertEqual(m.batch.width(m.BUTTONS[55867]),152)
        self.assertEqual(m.PAGES[55729][0],('If Buné wishes to fight,',))
        self.assertEqual(m.NAMES['*NPCname $3B'][2],'Pappenheim')
        with patch.dict(m.PAGES,{55900:(m.PAGES[55900][0]+m.PAGES[55900][1],)}):
            with self.assertRaisesRegex(ValueError,'Steam page'):
                m.source(self.base)

    def test_logic_and_pause_count(self):
        size=m.source(self.base)
        for n,lines in m.AT.items():
            pos,end=self.info['events'][n]
            head,tail=(a+0x3c0000 for a in m.NATIVE[n])
            first=0x3c0000+lines[0][1]
            self.assertEqual(self.cart[pos:self.info['positions'][lines[0][0]]],self.base[head:first])
            last,at=lines[-1]
            post=self.base[0x3c0000+at+size[last]:tail]
            self.assertEqual(self.cart[end-len(post):end],post)
            for (line,start),(following,after)in zip(lines,lines[1:]):
                old=self.base[0x3c0000+start+size[line]:0x3c0000+after]
                next_at=self.info['positions'][following]
                self.assertEqual(self.cart[next_at-len(old):next_at],old)
            self.assertEqual(self.cart[pos:end].count(0x2c),
                             self.base[head:tail].count(0x2c)+(n==0x95d))
            if n in (0x95b,0x95c,0x95d):
                self.assertEqual(post[0],0x31)
                self.assertEqual(self.cart[pos:end].count((100000).to_bytes(4,'little')),2)

    def test_overlap_guards(self):
        for address in (0x4dddc0,0x4de770,0x4deb80,0x51b1d8,0x3c6d3f,m.g.home.slot(0x95d),m.q.HOOK):
            altered=bytearray(self.base)
            altered[address]^=1
            with patch.object(m,'PARENT',m.r.sha(altered)):
                with self.assertRaises(ValueError):
                    m.event(altered)

    def test_assisted_branches(self):
        data=proof.verify()
        self.assertEqual((data['frames'],data['screens'],data['probes']),(29690,119,74184))
        self.assertEqual(len(data['visits']),21)
        self.assertEqual(sum(v['spent']for v in data['visits']),600000)
        self.assertEqual(sum(v['scene']=='262'for v in data['visits']),5)
        self.assertEqual(len(data['boundary']),11)
        self.assertEqual(data['boundary']['industry-0-13'],[True,False])
        self.assertEqual(data['boundary']['social-10-1'],[True,True])


if __name__=='__main__':
    unittest.main()
