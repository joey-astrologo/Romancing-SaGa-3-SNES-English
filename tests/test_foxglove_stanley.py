"""Stanley sources, selectors, progress, controller and exact screen proofs."""
import json
import unittest
from unittest.mock import patch

from tools import foxglove_stanley_check as q

t,u=q.t,q.u


class Stanley(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_dispatch(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{*range(0x24,0x2e),0x37,0x38})
        self.assertEqual([(a,len(d))for a,d in self.info['edits']if len(d)!=5],
                         [(0x73a210,1266),(0x72cf12,159),(0x73ac88,315),(0x72d061,40)])
        marks=set(self.info['marks'])
        self.assertEqual(len(marks),306)
        for n,(first,end)in self.info['events'].items():
            slot=t.f.event_direct.SLOT
            self.assertEqual(slot.unpack_from(self.cart,t.f.slot(n)),(first&65535,0x73,end&65535))
        for first,end,_ in t.REGIONS:
            for pc in range(first,end):
                quarter,index=divmod((pc-t.bank.FIRST)//8,2048)
                byte=self.cart[t.bank.TABLES[quarter]+index]
                self.assertEqual(bool(byte&(1<<(pc%8))),pc in marks)
        with self.assertRaisesRegex(ValueError,'Expected Purslane'):
            t.event(self.cart)

    def test_source(self):
        self.assertEqual(set(t.PAGES),{73040,73051,73064,73075,73084,73097,73106,73116,
                                       73130,73137,73446,73449,73451,73453,73462,73472})
        for a in (*t.ACTORS.values(),0x3a112f,0x3a11da):
            changed=bytearray(self.base)
            changed[a]^=1
            with self.assertRaises(ValueError):
                t.source(changed)
        with patch.dict(t.PAGES,{73097:t.PAGES[73097][:1]}):
            with self.assertRaisesRegex(ValueError,'Unexpected wording 73097'):
                t.source(self.base)
        self.assertIn("men and we'd've",t.PAGES[73137][0])
        for script,lines in t.LINES.items():
            for line in lines:
                for page in t.PAGES[line]:
                    self.assertLessEqual(len(page),3 if script in t.NARROW else 4)
                    self.assertLessEqual(max(map(t.f.batch.width,page)),128 if script in t.NARROW else 208)

    def test_progress(self):
        for address,n in ((0x73a43d,0x28),(0x73a594,0x2a),(0x73a664,0x2b)):
            self.assertEqual(self.cart[address:address+3],t.h(t.TAILS[n]))
            first,last=self.info['events'][n]
            self.assertEqual(self.cart[first:last].count(t.h(t.TAILS[n])),1)
        self.assertEqual(self.cart[0x73a652:0x73a664],t.h('4e0150')*6)
        menu=self.info['waits'][73446][0]
        self.assertEqual(self.cart[menu-6:menu+3],t.h('4e01504e0150282526'))
        for n,head in t.HEADS.items():
            at=self.info['events'][n][0]
            self.assertEqual(self.cart[at:at+len(t.h(head))],t.h(head))
        for n in (0x2e,0x2f,0x30,0x39):
            at=t.f.slot(n)
            self.assertEqual(self.cart[at:at+5],self.base[at:at+5])

    def test_controllers(self):
        proof=q.verify()
        self.assertEqual(proof,dict(pairs=25,ticks=66097,panels=27,marks=306,scripts=12,records=16))
        self.assertEqual(proof,json.loads((q.ROOT/'results.json').read_text())['proof'])
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
        self.assertEqual(len(u.STATES),14)
        self.assertEqual(u.inputs('back',True)[1][35229],0)
        self.assertEqual(u.inputs('banter',True)[1][35229],8)

    def test_mesen(self):
        reader=q.probes()
        self.assertEqual(reader,dict(selectors=3072,probes=147912,hits=1110,prior=7069))
        self.assertEqual(reader,json.loads((q.ROOT/'results.json').read_text())['reader'])
