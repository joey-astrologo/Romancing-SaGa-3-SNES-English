import json
import re
import unittest
from tools import chicory_check as proof

c=proof.c


class Chicory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=proof.t.parent()

    def test_slots_and_commands(self):
        cart=c.build(self.base)
        info=c.event(self.base)
        self.assertEqual(c.r.sha(cart),proof.SHA)
        self.assertEqual(len(set(info['marks'])),186)
        self.assertEqual(set(info['events']),set(c.NATIVE))
        self.assertEqual(cart[0x3cd01b:0x3cd866],self.base[0x3cd01b:0x3cd866])
        self.assertEqual(cart[0x53fd19:0x540000],self.base[0x53fd19:0x540000])
        self.assertEqual(cart[0x53cd50:0x53cd52],self.base[0x3cd41d:0x3cd41f])
        self.assertEqual(len(info['waits'][0xb6f]),2)
        for k,(start,end)in info['events'].items():
            a,b=c.NATIVE[k]
            lo,hi,_=c.REGIONS[k]
            self.assertEqual(start,lo)
            self.assertLess(end,hi)
            self.assertEqual(cart[end],0)
            spans=[(0x3c0000+x,0x3c0000+y)for x,y in c.RANGES.values()if a<=0x3c0000+x<b]
            before=spans[0][0]-a
            after=b-spans[-1][1]
            self.assertEqual(cart[start:start+before],self.base[a:a+before])
            self.assertEqual(cart[end-after:end],self.base[b-after:b])
        self.assertEqual(cart[info['waits'][0xb6f][-1]-1:info['waits'][0xb6f][-1]+1],c.h('242c'))

    def test_sources_and_storage(self):
        self.assertEqual((len(c.PAGES),len(c.NATIVE)),(13,9))
        ledger=json.loads((c.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(c.PAGES)&{v[0]for e in ledger['events']for v in e['translated']})
        for key in c.NATIVE:
            self.assertFalse(ledger['events'][key]['translated'])
            self.assertFalse(ledger['events'][key]['seen'])
        for addr in (0x67a21c,0x67a50b,0x3cd41d,0x3d1480,0x3d14a0,0x3d14b0,c.s.p.BIT,
                     *[0x3c0000+lo for lo,_ in c.RANGES.values()],*[c.s.c.t.c.home.slot(n)for n in c.NATIVE],
                     *[addr for lo,hi,_ in c.REGIONS.values()for addr in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                c.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],data['windows'],data['pictures']),(405759,134992,309,379))
        self.assertEqual(len(data['assisted']),16)
        self.assertEqual([r['returned']for r in data['cold']],[134702,135002,135132])
        self.assertEqual([r['treasury']for r in data['assisted']if r['treasury']],
                         [[0,1000000],[65535,1065535],[0,1000000]])
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_wrong_choice_and_name(self):
        for route,tick,other,name in [('yes',134580,'later','stock'),('later',134880,'no','stock'),
                                      ('no',134730,'no','JulianA')]:
            im=proof.k.v.pixels(proof.ROOT/'trial'/route/f't{tick}.png')
            with self.subTest(tick=tick),self.assertRaisesRegex(ValueError,'Different lettering'):
                proof.ink(im,*proof.plan(other,name)[tick][-1])

    def test_reject_lost_input_and_changed_party(self):
        def tail(d):
            return [x.split()for x in (proof.ROOT/d/'yes/field.tsv').read_text().splitlines()[proof.t.START:]]
        old,new=tail('control'),tail('trial')
        i=134375-proof.t.START
        new[i][14]='255'
        with self.assertRaisesRegex(ValueError,'Unexpected inputs'):
            proof.gameplay(old,new,'yes')
        new[i][14]='8'
        new[-1][12]='different'
        with self.assertRaisesRegex(ValueError,'Gameplay changed'):
            proof.gameplay(old,new,'yes')
