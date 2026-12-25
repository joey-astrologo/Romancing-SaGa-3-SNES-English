from unittest import TestCase
from unittest.mock import patch
from tools import basil_sinon as b


class SinonFarewell(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.parent()
        cls.image=b.build(cls.base)
        cls.info=b.event(cls.base)

    def test_boundaries(self):
        self.assertEqual(b.r.sha(self.image),b.SHA)
        self.assertEqual(self.info['events'],{0xb5e:(0x53b360,0x53b8e5)})
        self.assertEqual(len(set(self.info['marks'])),255)
        self.assertEqual(len(self.info['pauses']),14)
        self.assertEqual(self.image[0x53b360:0x53b389],self.base[0x3cd11d:0x3cd146])
        self.assertEqual(self.image[0x53b8d1:0x53b8e5],self.base[0x3cd2d7:0x3cd2eb])
        self.assertIn(bytes.fromhex('480003804b0017202b404d29'),self.image[b.START:b.END])
        self.assertTrue(all(self.image[k]==0x2c for k in self.info['pauses']))
        for i,j in [(0x537000,0x538000),(0x5d3380,0x5d3800),(0x5d1100,0x5d17c0),
                    (0x540000,0x542000),(0x3cd11d,0x3cd2eb),(0x5335c0,0x533700)]:
            self.assertEqual(self.image[i:j],self.base[i:j])
        with self.assertRaisesRegex(ValueError,'source'):
            b.build(self.image)

    def test_names_and_words(self):
        self.assertEqual([k for k,_ in self.info['names']],
            ['Thomas','Pidona','Pidona','Clemens','Ludwig','Ludwig','Pidona','Pidona','Myules'])
        for name,pc in self.info['names']:
            self.assertEqual(self.image[pc-2:pc],bytes.fromhex(b.TOKENS[name][1]))
        self.assertEqual(len(self.info['actors']),3)
        for address in self.info['actors']:
            self.assertEqual(self.image[address-2:address],bytes.fromhex('3900'))
        data=b.t.source()
        for line in b.PAGES:
            with self.subTest(line=line),patch.object(b.t,'source',return_value={**data,line:'Changed!⏸'}):
                with self.assertRaisesRegex(ValueError,'Steam'):
                    b.event(self.base)

    def test_changed_mirrors(self):
        for address in (*b.AREAS,b.SLOT,0x3cd146):
            changed=bytearray(self.base)
            changed[address]^=1
            with self.subTest(address=address),self.assertRaisesRegex(ValueError,'Changed'):
                b.guard(changed)
        changed=bytearray(self.base)
        changed[0x8100:0x8104]=bytes.fromhex('2260b353')
        with self.assertRaisesRegex(ValueError,'reference'):
            b.guard(changed)
        changed=bytearray(self.base)
        pc=b.g.f.TABLE
        changed[pc:pc+5]=b.castle.slot_data(b.START-1,b.START)
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            b.guard(changed)

    def test_name_chain(self):
        mutated=bytearray(self.base)
        mutated[0x5d1a63]^=1
        with self.assertRaisesRegex(ValueError,'fallback'):
            b.event(mutated)
        mutated=bytearray(self.base)
        mutated[0x5d1a22:0x5d1a26]=bytes.fromhex('5c00545d')
        with self.assertRaisesRegex(ValueError,'cave hook'):
            b.event(mutated)
        mutated[0x5d5476:0x5d547a]=bytes.fromhex('5c2a2154')
        self.assertEqual(b.event(mutated)['edits'][-1],(0x5d5476,bytes.fromhex('5c40305d')))

    def test_letter_taps(self):
        left,right=b.tape('original'),b.tape('english')
        self.assertEqual([i for i,(x,y)in enumerate(zip(left,right))if x!=y],
                         [k+n for k in (113323,113339,113347) for n in range(3)])
        self.assertEqual([i for i,(x,y)in enumerate(zip(left,b.tape('joint')))if x!=y],
                         [k+n for k in (113323,113347) for n in range(3)])

    def test_replays(self):
        self.assertEqual(b.verify(),dict(ticks=25115,pauses=14,rows=33,edits=5,npc_changes=6326))

    def test_marker_sweep(self):
        self.assertEqual(b.verify_standalone_probes(),dict(slots=3072,samples=229379,bank53=3730,bank55=391))
