import unittest
from tools import begonia as b,cartridge_audit,residents_check
u,t=b.u,b.tests


class ShortConversations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.storage(cls.before)
        cls.cart=u.trial()

    def test_layout_and_branches(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),22)
        self.assertEqual(data.pop('stock'),dict(offers=[1000,2000,2745],wallet=2845))
        self.assertEqual([samples[key]['wallet'] for key in ('first','second','third','fight')],
                         [1100,2100,2845,100])
        self.assertEqual(data,dict(records=69,events=16,pages=72,options=17,size=5030,blocks=913,
                                  free75=16008,pixels=86683,captured_records=69,screens=73,menus=20))
        self.assertEqual(len(set(sum(u.LINES.values(),()))),70)
        shots=t.pictures()
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                old=u.r.rom_bytes() if key=='third' else self.before
                self.assertTrue((u.folder(old,key)/(b.earlier(key,name)+'.png')).is_file())

    def test_split_markers(self):
        # Synthetic free span across the two physical tables.
        p=cartridge_audit.cosmos
        raw=bytearray(self.before)
        a=p.FIRST+32760
        raw[a:a+16]=u.r.rom_bytes()[a-0x400000:a+16-0x400000]
        raw[p.LOW+4095]=raw[p.HIGH]=0
        spans=[(a,a+15,[a,a+7,a+8,a+14])]
        edit=u.field_blocks.marker_edits
        self.assertEqual(edit(raw,spans,'75'),[(p.LOW+4095,b'\x81'),(p.HIGH,b'\x41')])
        raw[p.HIGH]=1
        with self.assertRaisesRegex(ValueError,'75 marker in use'):
            edit(raw,spans,'75')
        with self.assertRaisesRegex(ValueError,'Bad 75 marker'):
            edit(raw,[(a,a+15,[a+15])],'75')

    def test_scope_and_money(self):
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('4D','4F','73'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(set(new['75']['occupied'])-set(old['75']['occupied']),
                         {f'{i:03X}' for i in self.groups})
        self.assertEqual(self.groups[0x634][1],b'\x0b\xf4')
        a,z=residents_check.bounds(self.cart,0x45)
        bad=bytearray(self.cart)
        bad[bad.index(u.h('480103b90a00'),a,z)+3]^=1
        with self.assertRaisesRegex(ValueError,'Wrong field control'):
            t.town.directory(bad,self.groups,bank='75')
