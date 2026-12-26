import json
import re
import unittest
from tools import cress_check as proof

c=proof.c


class Cress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.run.parent()

    def test_storage_and_commands(self):
        image=c.build(self.base)
        self.assertEqual(c.r.sha(image),proof.SHA)
        info=c.event(self.base)
        self.assertEqual(info['events'],{0x448:(0x53e628,0x53e6de),0x44d:(0x53ce30,0x53ce87)})
        self.assertEqual(len(set(info['marks'])),39)
        self.assertEqual(image[0x3b1d93:0x3b1e6d],self.base[0x3b1d93:0x3b1e6d])
        ledger=json.loads((c.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(c.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        for k,(start,stop)in info['events'].items():
            length=len(c.PREFIX[k])
            self.assertEqual(image[start:start+length],self.base[c.NATIVE[k][0]:c.NATIVE[k][0]+length])
            self.assertFalse(ledger['events'][k]['seen'])
            self.assertEqual(image[stop],0)
        self.assertEqual(image[0x3b1da9:0x3b1dab],bytes.fromhex('3900'))
        self.assertEqual(image[0x67a298:0x67a29d],bytes.fromhex('90054c30a3'))
        self.assertEqual(image[0x67a380:0x67a500],self.base[0x67a380:0x67a500])
        self.assertEqual(image[0x69a500:0x69a600],self.base[0x69a500:0x69a600])
        self.assertEqual(image[0x69a640:0x69a900],self.base[0x69a640:0x69a900])

    def test_guards(self):
        for addr in (0x67a21c,0x67a50b,0x3b1da9,0x3b1dab,0x3b1e50,0x3b1e6c,0x67a298,0x67a330,
                     0x69a600,0x69a63f,c.s.p.BIT,*range(0x3d1480,0x3d14c0,8),
                     *[c.s.c.t.c.home.slot(n)for n in c.NATIVE],
                     *[addr for lo,hi,_ in c.REGIONS.values()for addr in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                c.build(changed)
        for addr in (0x69a5f8,0x67a330,0x53e628):
            changed=bytearray(self.base)
            changed[0x1000:0x1004]=bytes([0x22])+addr.to_bytes(3,'little')
            with self.subTest(address=hex(addr)),self.assertRaisesRegex(ValueError,'Occupied .*reference'):
                c.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],len(data['assisted'])),(274392,114752,64))
        self.assertEqual([r['returned']for r in data['cold']],[[136426,136889],[136726,137189]])
        self.assertEqual(data['earlier'],{'runs':29,'frames':142376})
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_fixed_name_and_late_exit(self):
        a,z=[proof.ROOT/side/'yes'for side in ('control','trial')]
        with self.assertRaisesRegex(ValueError,'Different lettering'):
            proof.pictures(a,z,'yes',6,'stock')
        old=proof.evidence(a,proof.PARENT,'yes',0,'stock',True)
        new=proof.evidence(z,proof.SHA,'yes',0,'stock',True)
        new[136889-proof.t.START][7]='1'
        with self.assertRaisesRegex(ValueError,'Changed kitchen route'):
            proof.gameplay(old,new,'yes')
