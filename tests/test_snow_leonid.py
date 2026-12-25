from unittest import TestCase
from tools import snow_leonid as s


class CastleEntrance(TestCase):
    def test_independent_gate(self):
        base=s.SOURCE.read_bytes()
        self.assertEqual(s.t.source()[45561],'\nShould we go in...?⏸')
        for layout,stop in [('A',0x532ae5),('B',0x532ad5),('C',0x532af3)]:
            image=s.gate(base,layout)
            info=s.gate_info(image)
            self.assertEqual(s.r.sha(image),s.GATES[layout])
            self.assertEqual(info['events'],{0x4d8:(0x532a80,stop)})
            self.assertEqual(info['pauses'],[stop-12])
            self.assertEqual(image[0x41183d:0x411842],bytes(5))
            self.assertEqual(image[0x3b4ac1:0x3b4d44],base[0x3b4ac1:0x3b4d44])
            self.assertEqual(image[0x542000:0x542500],base[0x542000:0x542500])
            self.assertEqual(image[0x5d1000:0x5d3800],base[0x5d1000:0x5d3800])
            self.assertEqual(image[0x540540:0x540550],base[0x540540:0x540550])
            self.assertEqual(image[0x540560:0x540570],base[0x540560:0x540570])
            with self.assertRaisesRegex(ValueError,'Wrong Snow'):
                s.gate(image,layout)

    def test_reserved_ranges(self):
        base=bytearray(s.SOURCE.read_bytes())
        base[s.GATE]^=1
        with self.assertRaisesRegex(ValueError,'Changed mirror'):
            s.guard(base,0x4d8,[s.GATE])
        base[s.GATE]^=1
        base[0x41183d:0x411842]=s.slot_data(s.GATE-1,s.GATE)
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            s.guard(base,0x4d8,[s.GATE])
        base[0x41183d:0x411842]=bytes(5)
        base[0x8100:0x8104]=bytes.fromhex('22802a53')
        with self.assertRaisesRegex(ValueError,'Possible reference'):
            s.guard(base,0x4d8,[s.GATE])
        with self.assertRaisesRegex(ValueError,'Marker outside'):
            s.bitmap(s.GATE,[s.GATE-1])

    def test_gate_controller(self):
        for layout in ('A','C'):
            result=s.verify_gate(layout)
            self.assertEqual(result['matched'],63368)
            self.assertEqual(result['wait'],(73019,73207))
            self.assertEqual(s.margins(s.ROOT/('gate-'+layout)/'t73140.png'),s.MARGINS[layout])
        self.assertEqual(s.margins(s.ROOT/'B/t73140.png'),(10,57))


class CastleWelcome(TestCase):
    def test_high_bank(self):
        base=s.SOURCE.read_bytes()
        visit=s.compile_visit(base)
        self.assertEqual(visit['limit'],0x53a2c6)
        self.assertEqual(len(visit['marks']),312)
        self.assertEqual([k for k,_ in visit['names']],['Monika','Leonid','Count','Monika',
                                                      'Loanne','Podorui','Mikhail','Monika'])
        self.assertEqual(len(visit['edits']),9)
        self.assertEqual(len(visit['waits']),13)
        self.assertEqual(visit['data'].count(bytes.fromhex('480003017b011720')),2)
        for layout,h in s.VISITS.items():
            image=s.build(base,layout)
            self.assertEqual(s.r.sha(image),h)
            self.assertEqual(image[s.VISIT:visit['limit']+1],visit['data'])
            self.assertEqual(image[s.MASK:s.MASK+384],s.bitmap(s.VISIT,visit['marks']))
            self.assertEqual(image[0x540000:0x542000],s.gate(base,layout)[0x540000:0x542000])
            self.assertEqual(image[0x542020:0x542022],bytes.fromhex('303e'))
            self.assertEqual(image[0x542060:0x542064],bytes.fromhex('5c00105d'))
            self.assertEqual(image[0x3b4ac1:0x3b4d44],base[0x3b4ac1:0x3b4d44])
        bad=bytearray(base)
        bad[0x410000:0x410005]=s.slot_data(0x539c10,0x539c20)
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            s.guard(bad,0x4d9,[s.VISIT])

    def test_native_and_edited(self):
        self.assertEqual(s.verify_visit(),dict(ticks=64545,waits=13,rows=32,names=8,assisted=6))

    def test_marker_dispatch(self):
        base=s.SOURCE.read_bytes()
        self.assertEqual(s.verify_probes(s.ROOT/'visit-A',base,s.build(base)),
                         dict(slots=3072,bank53=3220,bank55=391,samples=229379))

    def test_paired_cave_calibration(self):
        for layout,h in [('combo-A','14edaa0cc248fafa9bf6cce2b86c6fdb5cccbe159e776fc77565e67fe99cac3e'),
                         ('combo-C','e0ed4cb6d0f4ffb68e7642fa723b01ee7f2a6d6ef72d9e5f0fa823ec59947c91'),
                         ('paired-A','b6fb0ac37cace5de72ca68590480542fe1840e8dfbbeed92b23fd8e793a1e9a3'),
                         ('paired-C','d55be8ddb220ce17537d960bc40f0157f8da03a86a0aaaf575d3e03d3b85bd49')]:
            path=s.ROOT/layout
            self.assertEqual((path/'sha256.txt').read_text(),h)
            with (path/'field.tsv').open() as trial,(s.ROOT/'gate-A/field.tsv').open() as reference:
                for t in range(72870,s.t.STOP):
                    a,b=next(reference).split(),next(trial).split()
                    self.assertEqual(a[:5]+a[12:15]+a[-1:],b[:5]+b[12:15]+b[-1:],t)
                self.assertFalse(trial.read())

    def test_native_handoff(self):
        base=s.SOURCE.read_bytes()
        info=s.compile_visit(base,native=True)
        self.assertEqual(info['limit'],0x53a2c1)
        self.assertEqual(info['data'].count(bytes.fromhex('2c3c0006')),3)
        self.assertEqual(info['data'].count(bytes.fromhex('2b013c0006')),1)
        self.assertEqual(info['data'].count(bytes.fromhex('2b20480004511f')),1)
        for layout,h in s.PREFERRED.items():
            self.assertEqual(s.r.sha(s.preferred(base,layout)),h)
        self.assertEqual(s.verify_visit(native=True),dict(ticks=64545,waits=13,rows=32,names=8,assisted=10))
        self.assertEqual(s.verify_probes(s.ROOT/'single-A',base,s.preferred(base)),
                         dict(slots=3072,bank53=3220,bank55=391,samples=229379))

    def test_slower_taps(self):
        self.assertEqual(s.verify_reading(),
                         dict(native=(16,76776),historical=(17,76956),natural=(16,76776)))
