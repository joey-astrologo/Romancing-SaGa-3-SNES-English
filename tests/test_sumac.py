import json
import re
import unittest
from tools import sumac_check as proof

s=proof.s


class Sumac(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()

    def test_scripts_and_controls(self):
        info=s.event(self.base)
        cart=s.build(self.base)
        self.assertEqual(s.r.sha(cart),proof.SHA)
        self.assertEqual(len(set(info['marks'])),201)
        self.assertEqual(len(s.RECORDS),15)
        self.assertEqual(set(info['events']),{0x466,0x467,0x469,0x46f,0x470,0x472})
        self.assertEqual(cart[0x3b2354:0x3b2903],self.base[0x3b2354:0x3b2903])
        self.assertEqual(cart[0x3cd9eb:0x3cda3c],self.base[0x3cd9eb:0x3cda3c])
        for event in (0x466,0x46f):
            _,wait,choice=info['waits'][event]
            _,end=info['events'][event]
            _,native=s.NATIVE[event]
            self.assertEqual(cart[choice:end],self.base[native-8:native])
            self.assertEqual(cart[wait:wait+9],s.h('2c283334aa04682526'if event==0x466 else '2c283333aa04712526'))
        for event in (0x467,0x470,0x469,0x472):
            _,end=info['events'][event]
            _,native=s.NATIVE[event]
            tail=cart[info['waits'][event][-1]:end]
            self.assertEqual(tail,self.base[native-len(tail):native])
        ledger=json.loads((s.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(s.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})

    def test_collision_and_source_guards(self):
        for addr in (0x67a21d,0x67a50a,0x3d1480,0x3d1c50,0x3d1dc0,0x3cd9eb,0x3cda0a,0x3cda31,
                     s.START,s.STOP-1,s.p.BIT,*[lo for lo,_ in s.NATIVE.values()],
                     *[s.c.t.c.home.slot(n)for n in s.NATIVE]):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                s.build(bad)

    def test_visits(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],data['pictures'],data['windows']),(276602,79100,950,559))
        self.assertEqual(len(data['names']),72)
        self.assertEqual(data['late']['returned'],137769)
        self.assertEqual({(row['hero'],row['return1'],row['return2'])for row in data['cold']},
                         {('thomas',136603,138072),('khalid',136586,138080)})
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if not url.startswith('#'):
                self.assertTrue((proof.ROOT/url).is_file(),url)

    def test_edited_names_and_highlight(self):
        for hero,role,_,choice in proof.run.cases(['stock']):
            tick=proof.run.schedule(hero,role,choice)[1][1]-15
            a,b=[proof.ROOT/'names/trial'/proof.run.rel(hero,role,name,choice)for name in ('stock','typed')]
            diff,_=proof.compare(a,b,tick)
            if (hero,role)==('khalid',4):
                # Both Sarah captures change only the two animated decorations.
                changes=[(i%256,i//256)for i,pixel in enumerate(diff.getdata())if pixel!=(0,0,0)]
                self.assertEqual(len(changes),43)
                self.assertTrue(all(68<=y<95 and (56<=x<64 or 170<=x<182)for x,y in changes))
            else:
                self.assertIsNone(diff.getbbox())
        im=proof.k.v.pixels(proof.ROOT/'thomas/t136415.png')
        with self.assertRaisesRegex(ValueError,'Different ink'):
            proof.k.lettering(im,48,39,('Accompany him.','Part ways.'),1,proof.INK)
