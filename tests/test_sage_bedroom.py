import json
from unittest import TestCase
from tools import sage as s, sage_inn, sage_openings


class Bedroom(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.battle.parent()
        cls.image=s.bedroom.aligned(cls.base)

    def test_exact_steam_pages(self):
        info=s.bedroom.event(self.base)
        self.assertEqual(info['events'],{0x4dd:(0x538700,0x5389a5)})
        self.assertEqual((len(info['waits']),len(info['marks'])),(10,100))
        self.assertEqual(info['names'],[0x5387ff,0x5388f1,0x53893f])
        self.assertEqual(info['actors'],[0x5388fc,0x538904,0x538906])
        self.assertEqual(self.base[0x427796:0x427912],self.image[0x427796:0x427912])
        for i,pc in enumerate(info['waits']):
            if i==3:
                self.assertEqual(self.image[pc-2:pc],b'\x2b\x40')
            else:
                self.assertEqual(self.image[pc],0x2c)

    def test_ferry_reader(self):
        rom=self.image
        self.assertEqual(rom[0x5dc01c:0x5dc0b5],self.base[0x5dc01c:0x5dc0b5])
        self.assertEqual(rom[0x5d8094:0x5d8096],bytes.fromhex('d0de'))
        self.assertEqual(rom[0x5d80c6:0x5d80c9],bytes.fromhex('4c12c0'))
        self.assertEqual(rom[0x5dc012:0x5dc01c],bytes.fromhex('ad1bd5 c9dd04 f0f0 ebea'))
        self.assertEqual(rom[0x5dc00a:0x5dc00f],bytes.fromhex('e220 4c40ca'))
        self.assertEqual(sage_inn.verify()['party/short']['cursor'],[22597,22605])

    def test_conflicts(self):
        for addr in (s.bedroom.SLOT,0x5d8074,0x5d8094,0x5dc01c,0x5dca40,0x538700,0x542380):
            data=bytearray(self.base)
            data[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                s.bedroom.aligned(bytes(data))

    def test_next_scenes(self):
        data=sage_openings.verify()
        self.assertEqual(len(data),34)
        self.assertEqual(s.r.sha(json.dumps(data,sort_keys=True).encode()),
                         '6aa7c0218c05ceec74f362d1df7a6029d842e49df4da257b62ef2d225bb78b77')
        self.assertEqual(sum(bool(x['holds'])for x in data.values()),26)
        self.assertEqual(set(data[58414]['holds']),{'katarina','monika'})
        self.assertEqual(data[58549]['english'].count('*pause'),3)
        self.assertFalse({58427,58433,58455}&data.keys())
        bad=bytearray(s.read())
        bad[data[58549]['start']]^=1
        with self.assertRaisesRegex(ValueError,'58549'):
            sage_openings.source(bad)
