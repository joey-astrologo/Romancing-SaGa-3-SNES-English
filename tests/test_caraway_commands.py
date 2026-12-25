import json
import struct
import unittest
from tools import caraway_check as study

q=study.q


class BattleCommands(unittest.TestCase):
    def test_guarded_image(self):
        parent=q.walk.image()
        with self.assertRaisesRegex(ValueError,'Unexpected travel trial'):
            q.build(parent[:-1])
        spans=sorted(q.edits(parent))
        for (p,chunk),(end,_)in zip(spans,spans[1:]):
            self.assertLessEqual(p+len(chunk),end)
        trial=q.build(parent)
        self.assertEqual(q.r.sha(trial),q.SHA)
        self.assertEqual(trial[0x3d0000:0x3d3000],parent[0x3d0000:0x3d3000])
        self.assertEqual(trial[0x5e6963:0x5e6967],q.h('2240916a'))

    def test_row_geometry(self):
        lookup=q.lookup()
        positions=set()
        for offset,ptr,row,cells,delay in q.ROWS:
            size,width,position,y,n,dest,tiles,wait=struct.unpack_from('<8H',lookup,offset)
            title=q.LABELS[ptr][3]
            positions.add((title,row))
            self.assertEqual((size,width,position,y),(8 if title==study.L else 10,cells,0x404+512*row,row))
            self.assertEqual((n+1,dest,tiles,wait),(q.LABELS[ptr][5],0x8a30+1024*row,q.LABELS[ptr][4],delay))
            self.assertLessEqual(dest+512+n,0x9dff)
        self.assertEqual(positions,{(v,k)for h in ('sarah','ellen','thomas')
                                    for rows in study.PANELS[h].values() for k,v in rows.items()})

    def test_full_comparison(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.root/'results.json').read_text()))
        self.assertEqual(study.gallery(data),(study.root/'index.html').read_text())
        self.assertEqual(sum(d['screens']for d in data['routes'].values()),67)
        for key in study.clock.HITS:
            self.assertLessEqual(max(map(abs,data['clocks'][key])),500)
        self.assertEqual(data['clocks']['stock'],[0,0,0])
        self.assertEqual(data['clocks']['wide'],[0,0,0])
        del data['routes']['return/river']
        with self.assertRaisesRegex(ValueError,'Missing command checks'):
            study.gallery(data)
