from unittest import TestCase

from tools import snow_inn as t


class SnowInn(TestCase):
    def test_room_layout(self):
        parent=t.base()
        for name,n,limit in [('price',60,0x53311a),('guest',72,0x533155)]:
            with self.subTest(name=name):
                live=name=='guest'
                info=t.compile_event(parent,live)
                self.assertEqual(len(info['marks']),n)
                self.assertEqual(info['events'],{0x86c:(t.START,limit),0x87e:(limit+1,limit+136)})
                trial=t.apply(parent,live)
                self.assertEqual(t.r.sha(trial),t.DIGESTS[name])
                self.assertEqual(trial[limit+1:limit+136],parent[0x533101:0x533188])
                self.assertEqual(trial[t.START:t.START+0x7a],parent[t.START:t.START+0x7a])
                self.assertEqual(trial[limit-94:limit],parent[0x5330a2:0x533100])
                # The checksum and its complement are recomputed.
                self.assertEqual(trial[:0xffdc],parent[:0xffdc])
                self.assertEqual(trial[0xffe0:0x400000],parent[0xffe0:0x400000])

    def test_reject_changes(self):
        parent=t.base()
        for pos in [0x412a1c,0x412a76,0x5de61f,0x5dd01f,0x3c394e,0x2969,
                    t.START,t.BITS,0x533189,0x5aec00,0x5aed2c]:
            with self.subTest(address=hex(pos)):
                modified=bytearray(parent)
                modified[pos]^=1
                with self.assertRaises(ValueError):
                    t.compile_event(bytes(modified),True)
        with self.assertRaises(ValueError):
            t.compile_event(t.apply(parent,True),True)

    def test_live_numbers_and_routes(self):
        result=t.verify()
        self.assertEqual(result['special'],[40257,40275,40277,40279,40928])
        self.assertEqual(result['ordinary'],[41002,41022,41024,41080])
        for name,image in result['images'].items():
            runs=image['runs']
            self.assertEqual(image['frames'],24896)
            self.assertEqual(len(runs),17)
            self.assertEqual(runs['solo']['quote'],{
                'control':"It'll be 1 aurums for the 1 of you.",
                'price':"It'll be 1 aurum for the 1 of you.",
                'guest':"It'll be 1 aurum for you."
            }[name])
            self.assertEqual(runs['solo']['digits'],['2301','2301'])
            self.assertEqual(runs['solo']['release'],167625)
            for n in (0,2,10,11,21,101):
                ending='you.' if name=='guest' else 'the 1 of you.'
                self.assertEqual(runs[f'{n}-1']['quote'],f"It'll be {n} aurums for {ending}")
            if name!='control':
                self.assertEqual(runs['1-2']['quote'],"It'll be 1 aurum for the 2 of you.")
                self.assertEqual(image['routing'],dict(slots=3072,bank53=2918 if name=='guest' else 2906,
                                                       bank55=391,samples=229379))
            self.assertEqual(runs['6-4']['quote'],"It'll be 6 aurums for the 4 of you.")
            self.assertEqual(runs['paid']['money'],[2100,2098])
            self.assertEqual(runs['free']['money'],[2100,2100])
            self.assertEqual(runs['short']['money'],[1,1])
            self.assertEqual(runs['myules']['ink'],1217)
