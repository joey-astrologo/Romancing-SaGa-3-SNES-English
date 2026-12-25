import json
import unittest
from tools import cumin_walk_check as study

route=study.route


class PubFromPowerOn(unittest.TestCase):
    def test_input_intervals(self):
        self.assertEqual(route.moves('@15-32'),route.walk.thomas()[14:32])
        self.assertEqual(route.moves('p32'),b'\x08'*3+b'\xff'*27+b'\x08'*2)
        for piece in ('@0-1','@4-3','@1-999999'):
            with self.assertRaisesRegex(ValueError,'Invalid Thomas interval'):
                route.moves(piece)
        for hero,n in route.TABLE.items():
            a,b=route.tape(hero,False),route.tape(hero,True)
            self.assertEqual(a[:37000],route.walk.sister(hero))
            self.assertEqual(a[n:n+3],b'\x08'*3)
            self.assertEqual(len(a),len(b))
            self.assertEqual([k for k,(x,y)in enumerate(zip(a,b))if x!=y],
                             [197742,197743,197744]if hero=='sarah'else [])

    def test_replays(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.ROOT/'results.json').read_text()))
        self.assertEqual(data['thomas']['release'],116790)
        self.assertEqual(data['sarah']['events'],['48A','491','48B'])
        self.assertEqual(data['ellen']['events'],['488','48D','491','48E'])
        for h,frames,release,samples in [('sarah',198283,198119,35870),('ellen',226039,225804,35510)]:
            for mode in ['trial','control']:
                row=data[h][mode]
                self.assertEqual((row['frames'],row['release'],row['camp']),(frames,release,samples))
        keys=('thomas','sarah','ellen')
        self.assertEqual([data[h]['background']for h in keys],[46,4,0])
        self.assertEqual(sum(data[h]['windows']for h in keys),27)
        self.assertEqual(study.gallery(data),(study.ROOT/'index.html').read_text())
        self.assertEqual(study.thomas.gallery(data['thomas']),(study.thomas.ROOT/'index.html').read_text())
        data['sarah']['windows']=0
        with self.assertRaisesRegex(ValueError,'Missing controller runs'):
            study.gallery(data)
