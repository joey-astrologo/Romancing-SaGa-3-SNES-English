import unittest
from tools import seagrass as b,cartridge_audit
u,t=b.u,b.tests


class Anchors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.groups(cls.before)
        cls.cart=u.trial()

    def test_branches_and_pictures(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        self.assertEqual(len(data.pop('samples')),26)
        self.assertEqual(data,dict(records=41,events=14,pages=44,options=8,size=3022,blocks=426,
                                  free4F=2320,pixels=64106,captured_records=44,screens=86,menus=18))
        shots=t.pictures()
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                self.assertTrue((u.folder(self.before,key)/(name+'.png')).is_file())

    def test_source_and_cadence(self):
        sources={row.get('source',row['number']) for rows,_ in self.groups.values() for row in rows}
        self.assertEqual(len(sources),29)
        self.assertEqual(sources,set(sum(u.LINES.values(),())))
        self.assertEqual([r['source'] for r in self.groups[0x744][0]],
                         [37460]*3+[37479]+[37482]*3+[37496])
        self.assertEqual([r['line'] for r in self.groups[0x743][0]],[(34760,i) for i in range(5)])
        a,z=t.residents_check.bounds(self.cart,0x5fd)
        damaged=bytearray(self.cart)
        damaged[damaged.index(u.h('2b10'),a,z)+1]=17
        with self.assertRaisesRegex(ValueError,'Wrong field control'):
            t.town.directory(damaged,self.groups,bank='4F')

    def test_battle_selection(self):
        self.assertEqual(set(t.BATTLES.values()),set(range(0x13,0x19))-{0x14})
        self.assertNotEqual(t.BATTLES['fire5'],t.BATTLES['inferno5'])
        a,z=t.residents_check.bounds(self.cart,0x69c)
        for case in ['fire5','inferno5']:
            damaged=bytearray(self.cart)
            damaged[damaged.index(bytes([0x19,t.BATTLES[case]]),a,z)+1]^=1
            # Resolve the original trace path for this negative example.
            from unittest.mock import patch
            with patch.object(u,'folder',return_value=u.folder(self.cart,case)),self.assertRaisesRegex(ValueError,'Wrong battle'):
                t.path(damaged,case)
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('4D','75','73'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(set(new['4F']['occupied'])-set(old['4F']['occupied']),
                         {f'{i:03X}' for i in self.groups})
