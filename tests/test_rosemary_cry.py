"""Show of Wonders at the inn, ordinary visits and assisted story branches."""
from unittest import TestCase,skipUnless
from tools import rosemary_cry as c, rosemary_cry_check as k

EXPECTED={
    'narrow':'5e2a74204b772b8508e9ec0b16f67a9718ea234286dd78796d30a285bf74fda7',
    'wide':'9c9cf9f2557beb5b13764343d88aefa459e3a8dc3603b8d9a36b8dca98f331b3',
}


@skipUnless((c.z.FINAL/'test.sfc').is_file(),'Requires Rosemary and private source data')
class InnCry(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.pub.build(c.z.read())

    def test_source(self):
        lines=c.source(self.base)
        self.assertEqual(tuple(lines),c.LINES)
        self.assertEqual(lines[18500][5:7],['*pause','*newline'])
        self.assertEqual([lines[i][0] for i in c.LINES[-2:]],["Let's go!",'Not my problem.'])

    def test_overlay(self):
        for version,digest in EXPECTED.items():
            with self.subTest(version=version):
                wide=version=='wide'
                info=c.event(self.base,wide)
                trial=c.build(self.base,wide)
                self.assertEqual(c.r.sha(trial),digest)
                self.assertEqual(trial[0x410000:0x413c00],self.base[0x410000:0x413c00])
                self.assertEqual(trial[0x3c559b:c.SPEAKER],self.base[0x3c559b:c.SPEAKER])
                self.assertEqual(trial[c.SPEAKER:c.SPEAKER+2],c.h('4f5c'))
                self.assertEqual(trial[c.SPEAKER+2:0x3c5628],self.base[c.SPEAKER+2:0x3c5628])
                self.assertEqual(trial[c.START:c.START+2],c.h('4f24'))
                self.assertEqual(trial[info['end']-21:info['end']],self.base[0x3c5613:0x3c5628])
                marks=[i for i in range(c.CODE,c.END) if trial[c.marker(i)] & (1<<(i%8))]
                self.assertEqual(marks,info['marks'])
                self.assertEqual(len(marks),85)
                with self.assertRaises(ValueError):
                    c.build(trial,wide)

    def test_bad_source_or_collision(self):
        for i in (c.SPEAKER,0x3cdcb3,0x3cdc45,c.CODE,c.START,c.marker(c.START),c.HOOK,0x13ca20):
            bad=bytearray(self.base)
            bad[i]^=1
            with self.subTest(position=hex(i)),self.assertRaises(ValueError):
                c.build(bad)
        bad=bytearray(self.base)
        bad[0x6ab100:0x6ab104]=c.h('22 67 ca 53')
        with self.assertRaisesRegex(ValueError,'Referenced inn area'):
            c.build(bad)

    @skipUnless((k.ROOT/'wide-ordinary/cancel/core.json').exists(),'Requires paired inn captures')
    def test_emulator(self):
        self.assertEqual(k.verify(base=self.base),{key:dict(sha256=digest,transfer=1632,routing=229379,
            marks=85,pictures=18,ordinary_files=65) for key,digest in EXPECTED.items()})
        with self.assertRaisesRegex(ValueError,'Wrong ordinary inn cartridge'):
            k.verify_ordinary(k.ROOT/'narrow-ordinary',EXPECTED['wide'],c.z.FINAL/'inn')

    @skipUnless((k.ROOT.parent/'with-party/index.html').exists(),'Requires combined party captures')
    def test_party_overlay(self):
        from tools import rosemary_pub_party as party, rosemary_pub_check as members
        joined=party.build(self.base)
        folder=k.ROOT.parent/'with-party'
        data=k.verify(folder,base=joined,reference=members.ROOT)
        for mode in k.VERSIONS:
            wide=mode=='wide'
            trial=c.build(joined,wide)
            self.assertEqual(trial,party.build(c.build(self.base,wide)))
            self.assertEqual(data[mode]['sha256'],c.r.sha(trial))
            self.assertEqual(data[mode]['pictures'],18)
            for hero in ('male','female'):
                for choice in ('go','stay'):
                    name=f'{hero}-{choice}-{mode}'
                    images={p.name:p.read_bytes() for p in (k.ROOT/name).glob('*.png')}
                    self.assertTrue(images)
                    self.assertEqual(images,{p.name:p.read_bytes() for p in (folder/name).glob('*.png')})
