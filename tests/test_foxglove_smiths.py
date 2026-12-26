"""Four workshop recruits, guarded helper, both choice windows and saved progress."""
import json
import unittest
from tools import foxglove_smiths_check as q, foxglove_smiths_save as save

u,t=q.u,q.t


class Smiths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)
        cls.report=json.loads((q.ROOT/'results.json').read_text())

    def test_scripts_and_masks(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{0x2e,0x710,0x723,0x730,0x76e})
        self.assertEqual([(at,len(raw))for at,raw in self.info['edits']if at>>16==0x72],
                         [(0x72d119,56),(0x72d209,66),(0x72d160,82),(0x72d2c8,8),(0x72e7a0,69),(0x72e7ed,159)])
        marks=set(self.info['marks'])
        self.assertEqual(len(marks),688)
        for n,(first,end)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(n)),(first&65535,0x73,end&65535))
            for pc in range(first,end+1):
                index,byte=divmod((pc-t.bank.FIRST)//8,2048)
                self.assertEqual(bool(self.cart[t.bank.TABLES[index]+byte]&(1<<(pc%8))),pc in marks)
            self.assertEqual(self.cart[end],0)
        with self.assertRaisesRegex(ValueError,'Expected Tamarind'):
            t.event(self.cart)

    def test_helper_is_unused(self):
        pages,replies,scripts=t.source(self.base)
        self.assertEqual(len(replies),8)
        self.assertEqual(len(pages),8)
        self.assertTrue(all(len(x)<=4 for group in pages.values()for x in group))
        t.vacant(self.base,scripts,0x76e)
        with self.assertRaisesRegex(ValueError,'Possible native selector or actor'):
            t.vacant(self.base,scripts,0x731)
        for at,raw in ((0x38210f,b'\x6e\x07'),(scripts[0x2e][0],b'\x07\x6e'),
                       (0x73a210,b'\x07\x6e')):
            bad=bytearray(self.base)
            bad[at:at+2]=raw
            with self.assertRaisesRegex(ValueError,'Possible'):
                t.vacant(bad,scripts,0x76e)

    def test_calls_and_gates(self):
        pc,end=self.info['events'][t.SHARED]
        for role in t.f.SPEAKERS:
            self.assertEqual(self.cart[pc:pc+6],bytes([0x33,0xa9,role*17,0x4e,2,0x4e]))
            self.assertEqual(self.info['pieces']['voice',role][1][0],pc+7)
            pc+=7+self.cart[pc+6]
        self.assertEqual(pc,end)
        for n,(actor,flag)in t.ACTORS.items():
            first,end=self.info['events'][n]
            call=self.info['calls'][n]
            self.assertEqual(self.cart[call-9:call+3],t.h('33c0002e2e2c28076e2c294f'))
            self.assertEqual(self.cart[end-6:end],bytes([0x35,flag,0x88,0x32,0x0a,0x71]))
            self.assertEqual(self.cart[actor:actor+2],n.to_bytes(2,'little'))
            self.assertEqual(self.cart[first:end].count(t.h('076e')),1)

    def test_fallback(self):
        image=t.build(self.base,inline=0x2e)
        self.assertEqual(t.r.sha(image),'b6ed08f1f484987183f51f716545404a52fd70dd656e738725165ddb5fe348e9')
        for n in (0x710,0x723,0x730,0x76e,0x521):
            p=t.f.slot(n)
            self.assertEqual(image[p:p+5],self.base[p:p+5])

    def test_roles_and_save(self):
        check=q.verify()
        self.assertEqual(check,dict(pairs=36,ticks=192540,panels=264,marks=688,restored=11494,scripts=4,records=12))
        self.assertEqual(save.verify(),self.report['save'])
        self.assertEqual((q.ROOT/'index.html').read_text(),q.gallery())

    def test_cpu(self):
        self.assertEqual(q.probes(),dict(selectors=3072,probes=147912,hits=1798,prior=7069))
