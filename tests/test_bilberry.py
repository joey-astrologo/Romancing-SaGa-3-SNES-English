import unittest
from tools import bilberry as u,bilberry_check as b,field_matches as matches,loquat_trial


class Bilberry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.build(cls.before)
        cls.data=b.verify(cls.cart)

    def test_diagnostic_choices(self):
        self.assertEqual(self.data['pixels'],4368)
        self.assertEqual(len(u.script(self.before).marks),18)
        self.assertEqual(self.data['branch']['scan'],dict(selected=1266,candidates=69899,marked=67934))
        self.assertEqual(self.cart[u.END:u.END+16],u.h('4f0306014f0306004f0300014f030000'))
        self.assertEqual(self.before[0xa89e:0xa8cf],self.cart[0xa89e:0xa8cf])
        self.assertEqual(self.before[0xb7b1:0xb847],self.cart[0xb7b1:0xb847])

    def test_choice_inventory(self):
        d=self.data['choices']
        self.assertEqual(d['original'],556)
        self.assertEqual(d['selected'],d['direct']+d['delegated'])
        self.assertEqual(sum(d[k] for k in ('selected','name_rows','forge','redirects','trial')),d['original'])
        m=self.data['matches']
        self.assertEqual(m['recruitment'],{'Add to party.':23,'Recruit.':4})
        self.assertEqual((m['records'],len(m['rows'])),(568,802))
        self.assertEqual(m['counts']['Loquat'],8)
        self.assertEqual(m['counts']['dormant'],5)
        self.assertEqual(m['counts']['number'],480)
        self.assertEqual(len(set((n,i,p) for n,i,p,_ in m['rows'])),802)

    def test_fixed_bold(self):
        for line in ('Recruit.','Add to party.','Robin out!','Tell me about the Abyss Gates.'):
            s=u.field_blocks.Script()
            s.row(line,14)
            self.assertEqual(matches.fixed_text(s.data,dict.fromkeys(s.marks,True)),line)

    def test_source_guard(self):
        for p in (u.NATIVE+4,0xb83b,u.END+3):
            bad=bytearray(self.before)
            bad[p]^=1
            with self.assertRaisesRegex(ValueError,'Diagnostic event source'):
                u.script(bad)

    def test_separate_trials(self):
        def writes(changes):
            return {p+j for p,_,v in changes for j in range(len(v))}
        self.assertFalse(writes(u.changes(self.before))&writes(loquat_trial.changes(self.before)))
