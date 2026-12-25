"""Two titles, one actor and two guarded additions to existing dispatchers."""
from unittest import TestCase,skipUnless
from tools import parsley_battle as b


def branch(pc,data,index):
    return pc+index+2+int.from_bytes(data[index+1:index+2],'little',signed=True)


class PartyTitles(TestCase):
    def test_dispatch(self):
        edits=dict(b.recipe(bytes(0x600000)))
        self.assertEqual(0x5eea05+edits[0x5eea04][0],0x5eea17)
        slash=edits[0x5eea17]
        self.assertEqual(slash[:4],b.h('e06a28d0'))
        self.assertEqual(branch(0x5eea17,slash,3),0x5eea14)
        self.assertEqual(slash[5:],b.h('5c00ea60'))
        code=edits[0x60ea00]
        self.assertEqual(code[:4],b.h('c94c15d0'))
        self.assertEqual(code[5:11],b.h('a580c90500f0'))
        self.assertEqual(code[branch(0,code,3):16],b.h('5c6ddb5e'))
        self.assertEqual(code[branch(0,code,10):18],b.h('6828'))
        self.assertEqual(0x5ed92a+edits[0x5ed929][0],0x5ed931)
        knee=edits[0x5ed931]
        self.assertEqual(knee[:4],b.h('c94c15d0'))
        self.assertEqual(branch(0x5ed931,knee,3),0x5ed92d)
        self.assertEqual(knee[5:],b.h('5c60eb60'))
        self.assertEqual(edits[0x60eb60][:5],b.h('ab7afa6828'))

    def test_frames(self):
        self.assertEqual(b.CHANGED,(*range(17801,17835),*range(22781,22815)))
        self.assertEqual((len(set(b.RAW)),len(b.MEMORY)),(330,415))
        self.assertFalse(set(b.CHANGED)&set(range(19861,19961)))
        self.assertEqual([b.o.battle_response.layout(v[0],v[3])[0]for v in b.ACTION.values()],
                         [(9,10),(9,9),(3,10)])

    def test_bounds_and_outlines(self):
        for first,entry in b.ACTION.items():
            title,_,_,width,left,_,_=entry
            ink=b.o.battle_response.layout(title,width)[1]
            edge={(i+x,j+y)for i,j in ink for x,y in ((1,0),(0,1),(-1,0),(0,-1))}-ink
            live=bytearray(256*224*2)
            for shade,points in ((b.h('fbde'),ink),(b.h('c318'),edge)):
                for i,j in points:
                    loc=512*(7+j)+2*(left+i)
                    live[loc:loc+2]=shade
            blank=bytes(len(live))
            b._picture(first,blank,live)
            live[-1]=3
            with self.assertRaisesRegex(ValueError,'outside'):
                b._picture(first,blank,live)
            live[-1]=0
            live[loc:loc+2]=bytes(2)
            with self.assertRaisesRegex(ValueError,'outline'):
                b._picture(first,blank,live)

    @skipUnless((b.p.FINAL/'test.sfc').exists(),'private Parsley required')
    def test_mirror_and_graphics(self):
        base=b.p.read()
        self.assertEqual(b.r.sha(b.apply(base)),b.SHA)
        for at in (0x5ed929,0x5eea04,0x5ed931,0x5eea17,0x20ea00,0x60eb60,0x5ed940,
                   0x18edd0,0x3d286a,0x5ee200,0x60d280,0x60d380):
            damaged=bytearray(base)
            damaged[at]^=1
            with self.subTest(at=hex(at)),self.assertRaises(ValueError):
                b.edits(damaged)
        changed=bytearray(base)
        changed[0x300:0x303]=b.h('39ea60')
        with self.assertRaisesRegex(ValueError,'long address'):
            b.edits(changed)

    @skipUnless((b.PROOF/'results.json').exists(),'private battle recordings required')
    def test_recordings(self):
        report=b.standalone()
        self.assertEqual(sum(report[h]['party'] for h in b.o.SHOTS),107190)
        self.assertEqual(sum(report[h]['video'] for h in b.o.SHOTS),84903)
        self.assertEqual([report[h]['visible'] for h in ('ellen','sarah','monika')],[0,0,68])
        self.assertEqual(report['wide'],dict(ellen=40,sarah=42,monika=37))
        self.assertEqual((b.PROOF/'index.html').read_text().count('data:image/png;base64,'),6)
