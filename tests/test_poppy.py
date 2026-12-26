import json
import re
import unittest
from tools import poppy_check as proof

p=proof.p


class Poppy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.parent()

    def test_gear_commands(self):
        image=p.build(self.base)
        info=p.event(self.base)
        self.assertEqual(p.r.sha(image),proof.SHA)
        self.assertEqual(info['events'],{0x404:(0x53ad00,0x53ad6a),0x409:(0x53ad6b,0x53ae2d),
                         0x40a:(0x53ae48,0x53aefe),0x40b:(0x53aeff,0x53afb0),0x40c:(0x53afb1,0x53b02c)})
        self.assertEqual(len(set(info['marks'])),126)
        marks={pc for a,b,_ in p.AREAS for pc in range(a,b)
               if image[p.p.TABLE+(pc-p.p.LOW)//8]&(1<<(pc%8))}
        self.assertEqual(marks,set(info['marks']))
        self.assertEqual(image[0x3b090a:0x3b0a35],self.base[0x3b090a:0x3b0a35])
        self.assertEqual(image[0x53ae40:0x53ae48],self.base[0x53ae40:0x53ae48])
        for lo,hi,k in [(0x3b09fb,0x3b0a06,0x40b),(0x3b0a27,0x3b0a35,0x40c)]:
            end=info['events'][k][1]
            self.assertEqual(image[end-(hi-lo):end],self.base[lo:hi])
        for k in proof.SLOTS:
            at=p.s.c.t.c.home.slot(k)
            self.assertEqual(image[at:at+5],bytes(5))
        ledger=json.loads((p.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(p.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(any(ledger['events'][k]['translated']for k in p.NATIVE))

    def test_reject_collisions(self):
        for a in (0x3b090a,0x3b0a34,p.p.TABLE,*(p.s.c.t.c.home.slot(k)for k in range(0x403,0x40d)),
                  *(address for lo,hi,_ in p.AREAS for address in (lo,hi-1,lo-0x400000))):
            bad=bytearray(self.base)
            bad[a]^=1
            with self.subTest(address=hex(a)),self.assertRaises(ValueError):
                p.build(bad)
        for lo,_,_ in p.AREAS:
            bad=bytearray(self.base)
            bad[0x1000:0x1004]=bytes([0x22])+lo.to_bytes(3,'little')
            with self.assertRaisesRegex(ValueError,'Occupied gear reference'):
                p.build(bad)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((len(data['cases']),len(data['edges']),data['frames'],data['cold'],data['screens'],data['earlier']),
                         (26,36,213483,59472,118,43997))
        self.assertEqual([(r['frames'],r['restored'],r['cleared'],r['matchedThrough'])for r in data['rescues']],
                         [(35247,12369,12371,35246),(35263,12385,12387,20165)])
        self.assertEqual(sum(row['accepted']for row in data['edges']),25)
        self.assertEqual([row['returned']for row in data['cases'][:6]],[11059,10742,10711,8516,8508,9268])
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_reject_changed_gear(self):
        d=proof.ROOT/'trial/retrieve'
        for tick,phase,flag in ((10144,'worn',0),(10833,'hidden',16),(11073,'taken',240)):
            ram=(d/f'w{tick}.bin').read_bytes()
            proof.gear(ram,phase,flag)
            for addr in (0xf047,0xf04b,0xf32a,0xf369,0xf39e,0xf469,0xf4c3):
                bad=bytearray(ram)
                bad[addr]^=1
                with self.subTest(tick=tick,address=hex(addr)),self.assertRaisesRegex(ValueError,'Incorrect gear'):
                    proof.gear(bad,phase,flag)

    def test_reject_wrong_highlight_and_early_input(self):
        d=proof.ROOT/'trial/repeat'
        rows=[v.split()for v in (d/'field.tsv').read_text().splitlines()]
        proof.timing(rows,'repeat',10289,130,True)
        rows[11069-proof.t.LO][5]='53AFA5'
        with self.assertRaisesRegex(ValueError,'Changed equipment menu wait'):
            proof.timing(rows,'repeat',10289,130,True)
        im=proof.q.k.v.pixels(d/'t10770.png')
        lines,selected=proof.plan('repeat')[3]
        proof.ink(im,'repeat',lines,selected)
        with self.assertRaisesRegex(ValueError,'Wrong lettering'):
            proof.ink(im,'repeat',lines,1)
