from pathlib import Path
import unittest
from tools import dill as d,dill_weather as weather,dill_checks as suite

s,storm=d.s,d.storm


class StormTest(unittest.TestCase):
    def test_room(self):
        info=storm.event(s.read(),full=True,wide=True)
        self.assertEqual(info['events'],{0x840:(0x538a20,0x538fe2)})
        self.assertEqual(len(set(info['marks'])),263)
        self.assertEqual(len(info['stops']),14)
        self.assertEqual(info['waits'],[0x538a6c,0x538aac])
        self.assertEqual(len(d.event(s.read())['marks']),440)
        self.assertEqual(len(storm.source.source(s.read())),34)
        self.assertEqual(sum(v['event']==0x842 for v in storm.source.source(s.read()).values()),16)

    def test_guarded_input(self):
        for at in (storm.LO,storm.SLOT,storm.START,0x679040,0x5d33c3,0x5d3100,0x5d1a76,0x5d1d30):
            original=bytearray(s.read())
            original[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):
                storm.event(bytes(original),full=True,wide=True)

    def test_marker_data(self):
        info=d.event(s.read())
        bitmap=d.read()[d.layout.MASK:d.layout.LIMIT]
        points={d.layout.START+8*i+j for i,v in enumerate(bitmap) for j in range(8) if v&(1<<j)}
        self.assertEqual(len(points),676)
        self.assertEqual(len(points-set(info['marks'])),236)
        self.assertTrue(set(info['marks'])<=points)
        self.assertEqual(d.read()[d.layout.LIMIT:d.layout.LIMIT+2],bytes.fromhex('6098'))
        with self.assertRaises(ValueError):
            d.layout.expand(s.read(),[storm.START]*2,storm.END)

    def test_controller(self):
        self.assertFalse(storm.inserted(s.read()))
        self.assertTrue(storm.inserted(d.read()))
        for off in (0,510,600):
            self.assertEqual([i for i in range(2609,2673) if storm.button(i+off,off)==8],
                             [k+i for k in (2622,2637,2669)for i in range(4)])
        with self.assertRaises(ValueError):
            storm.button(2673)

    def test_rendering(self):
        result=weather.verify(d.FINAL/'storm')
        self.assertEqual(sum(x['rows'] for x in result['cases'].values()),306)
        for hero,digest in [('katarina','2e096a5da81386641a0e21fbe0ac83cf8317016aed110c5c42f6a8c2085105dc'),
                            ('monika','dbd5e8e1a92d90a1f0c115d1d337a45a410dcbf4b2180ebea9fdfb17722ebb6b')]:
            self.assertEqual(d.r.sha((d.FINAL/'storm/trial'/hero/'storm.tsv').read_bytes()),digest)

    def test_full_routes(self):
        for path in ('routes/monika','keyboard/camp/monika/Luna','keyboard/camp/monika/WWWWWWWW'):
            self.assertIn('states.z',weather.monika(d.FINAL/path))
        self.assertEqual(suite.journey()['frames'],137415)
        self.assertEqual(len(suite.town()),8)

    def test_funds(self):
        report=suite.wallet()
        self.assertEqual((report['snapshots'],report['forest']),(90,8))
