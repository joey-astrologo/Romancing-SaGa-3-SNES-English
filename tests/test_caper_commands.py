import json
import re
import unittest
from tools import caper_check as study,caper_fifth as fifth

c,m=study.c,study.m


class ForestCommands(unittest.TestCase):
    def test_independent_shortcut(self):
        data=fifth.verify()
        self.assertEqual(data,json.loads((fifth.ROOT/'results.json').read_text()))
        self.assertEqual(sum(x['screens']for x in data['routes'].values()),58)
        self.assertEqual(sum(x['frames']for x in data['routes'].values()),541143)
        self.assertEqual({x['label']for x in data['cases'].values()},{'Defend','Flee'})
        with self.assertRaisesRegex(ValueError,'shortcut guard'):
            fifth.build(c.image()[:-1])

    def test_cartridge(self):
        base=c.image()
        with self.assertRaisesRegex(ValueError,'Unexpected command base'):
            c.build(fifth.build(base))
        cart=c.build(base)
        self.assertEqual(c.r.sha(cart),c.SHA)
        self.assertEqual(cart[0x3d0000:0x3e0000],base[0x3d0000:0x3e0000])
        self.assertEqual(cart[fifth.HOOK+1],5)
        for name,(ptr,src,row,cells,delay)in c.ROWS.items():
            data=cart[0x6a0000+ptr:0x6a0010+ptr]
            self.assertEqual(c.struct.unpack('<8H',data),
                             (10,cells,0x404+row*512,row,c.LABELS[src][-1]-1,
                              0x8a30+row*1024,c.LABELS[src][-2],delay),name)
        self.assertEqual(len({x[1]for x in c.ROWS.values()}),6)

    def test_combined_comparison_and_release_hold(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.root/'results.json').read_text()))
        self.assertEqual(len(data['mesen']['draws']),32)
        self.assertEqual(len(data['mesen']['widths']),6)
        self.assertEqual({name for name,row in data['mesen']['widths'].items()if row[0]!=row[1]},
                         {'short','blade'})
        self.assertEqual(sum(len(row['screens']) for row in data['routes'].values()),29)
        self.assertEqual(len(m.CANCEL),8)
        self.assertFalse(data['extended_match'])
        self.assertEqual(data['transitions']['ellen']['changed'],{'F30E':[81,91]})
        self.assertEqual(data['transitions']['ellen']['following'],{})
        for hero in ('sarah','thomas'):
            self.assertEqual(set(data['transitions'][hero]['changed']),{'F30D'})
        self.assertEqual({h:v['field'] for h,v in data['differences'].items()},
                         {'thomas':42094,'sarah':43196,'ellen':29440})
        single=json.loads((fifth.ROOT/'results.json').read_text())
        html=study.gallery(data,single)
        self.assertEqual(html,(study.root/'index.html').read_text())
        for link in re.findall(r'(?:src|href)="([^"]+)"',html):
            if link.startswith('#'):
                self.assertIn(f'id="{link[1:]}"',html)
            else:
                self.assertTrue((study.root/link).is_file(),link)
        data['extended_match']=True
        with self.assertRaisesRegex(ValueError,'Missing Caper evidence'):
            study.gallery(data,single)
