"""Command titles at several points in the Loanne throne battle."""
import unittest
from struct import unpack_from
from tools import fennel_rows as m


class Rows(unittest.TestCase):
    def test_native_layout_and_bold(self):
        widths={'Knee Split':55,'Demilune':47,'Estoc':31,'Lightspeed':58,
                'Snake Shot':60,'Feint':28,'Masquerade':63,'Blunt Strike':65,
                'Moulin Rouge':70,'Alarm':31}
        self.assertEqual(set(widths),{v[4] for v in m.META})
        for _,_,_,w,title,_,_,n in m.META:
            points,length=m.brook.latin.compose(title,m.brook.batch.FONT)
            self.assertEqual(length,widths[title])
            self.assertLess(max(x for x,_ in points)+1,n//2-8)
            self.assertLessEqual(n,32*w if w!=5 else 32*w+16)
            self.assertEqual(len(m.mask(title,w,n)),n*2)
        with self.assertRaises(ValueError):
            m.mask('Feint',5,192)

    def test_both_forms_and_learned_slots(self):
        self.assertEqual(len(m.VISIBLE),403)
        self.assertEqual(set(m.EXAMPLES),{66800,66896,67005,67978,65650})
        self.assertEqual({i for t in m.EXAMPLES for i in m.VISIBLE[t]},set(range(13)))
        self.assertEqual({r[2]for r in m.META if r[4]=='Moulin Rouge'},{0x604,0x804})
        self.assertEqual({r[5]for r in m.META if r[4]=='Masquerade'},{52,77})
        self.assertEqual(m.META[1][2],0x0c04)
        self.assertNotIn(52747,m.VISIBLE)

    def test_reject_missing_text(self):
        with self.assertRaisesRegex(ValueError,'lettering'):
            m._ink(bytes(114688),0)


@unittest.skipUnless((m.d.FINAL/'test.sfc').is_file(),'Local Dill image')
class Cartridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=m.d.read()
        cls.image=m.apply(cls.source)

    def test_source_preservation(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(self.image[0x5d4177:0x5d417b],bytes.fromhex('5c008668'))
        self.assertEqual(self.image[0x3d0000:0x3e0000],self.source[0x3d0000:0x3e0000])
        self.assertIn(bytes.fromhex('af1bd57ec94a0b'),self.image[0x688600:0x688700])
        self.assertEqual(self.image[0x688600:0x688700].count(bytes.fromhex('547e68')),2)
        self.assertIn(bytes.fromhex('a580c907005ce90eea'),self.image[0x688600:0x688700])

    def test_table(self):
        rom=self.image
        for ptr,actor,origin,width,text,_,length,n in m.META:
            i=rom[0x688700+(ptr&255)]
            self.assertGreater(i,0)
            while True:
                self.assertLess(i,235)
                src,who,pos,w,count,dst,addr,size,delay=unpack_from('<9H',rom,0x688800+i)
                self.assertEqual(src,ptr)
                if (who,pos)==(actor,origin):
                    break
                i+=18
            self.assertEqual((w,count,size,dst),(width,n-1,length,0x8a30+2*(origin-0x404)))
            self.assertEqual(delay,2100-round(n*104/36))
            self.assertEqual(rom[0x680000+addr:0x680000+addr+2*n],m.mask(text,width,n))
        self.assertEqual(rom[0x688700+0xed],0)  # Earlier Demilune has its own path.

    def test_reject_changed_sources_hooks_and_destinations(self):
        for pc in (0x5d4177,0x2a0ee0,0x2380f,0x688900,0x68a400,0x3d28ec):
            source=bytearray(self.source)
            source[pc]^=1
            with self.subTest(address=hex(pc)),self.assertRaises(ValueError):
                m.edits(source)
        source=bytearray(self.source)
        source[0:4]=bytes.fromhex('22008668')
        with self.assertRaisesRegex(ValueError,'reference'):
            m.edits(source)

    def proof(self,root,control,trial):
        self.assertEqual(m.verify(root,control,trial),
                         dict(titles=10,rows=13,menus=15,visible=403,video=11137,
                              field=24851,memory=5974,frames=76480))
        self.assertEqual((root/'index.html').read_text().count('data:image/png;base64,'),10)

    @unittest.skipUnless((m.r.WORK/'fennel/single-rows/trial/screens.z').is_file(),'Local command proof')
    def test_dill_pair(self):
        self.proof(m.r.WORK/'fennel/single-rows',self.source,self.image)

    @unittest.skipUnless((m.r.WORK/'fennel/fixed/rows/trial/screens.z').is_file(),'Local Fennel pair')
    def test_fennel_pair(self):
        from tools import fennel as f
        self.proof(f.FINAL/'rows',f.read('story'),f.read('no_mastery'))
