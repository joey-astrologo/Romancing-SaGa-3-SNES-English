"""Check the approved BB scene, including the advance after all four holds."""
import unittest
import json
from tools import magnolia as m, magnolia_names as names, story_map as sm


class Magnolia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=m.ROOT
        cls.base=m.s.guarded()
        cls.image=m.combine(cls.base)

    def test_combined(self):
        self.assertEqual(self.image,(self.d/'test.sfc').read_bytes())
        self.assertEqual(m.r.sha(self.image),m.SHA)
        for lo,hi in ((0x556a40,0x556a80),(0x5ba3e8,0x5ba3ff),(0x542300,0x542360)):
            self.assertEqual(self.base[lo:hi],self.image[lo:hi])
        self.assertEqual(self.image[0x556262:0x556264],bytes.fromhex('006c'))
        with self.assertRaisesRegex(ValueError,'Wrong Sycamore'):
            m.combine(self.image)

    def test_default_through_next_pause(self):
        p=m.j.verify_combined(self.d,self.base,candidate=m.SHA)
        self.assertEqual(p['routing'],dict(slots=3072,prior=1662,current=167,samples=229379))
        self.assertEqual(p['pause'],[73977,74000])
        self.assertEqual(p['field'],23451)
        self.assertEqual(len(p['edits']),5)
        for name in ('boss.tsv','boss.z','trace.tsv','battle.tsv'):
            self.assertEqual((self.d/'trial'/name).read_bytes(),(m.s.ROOT/'guard/trial'/name).read_bytes())

    def test_edited_names(self):
        v=names.verify(self.d)
        self.assertEqual(len(v),17)
        self.assertEqual(min(t['margin']for t in v.values()),17)
        self.assertEqual(v['2-WWWWWWWW']['margin'],17)
        self.assertEqual(max(t['margin']for t in v.values()),26)
        self.assertTrue(all(t['julian']['gap']==5 for t in v.values()))

    def test_lost_input_rejected(self):
        changes=(('55545E','Changed hold'),('5554DA','Changed hold'),('55557D','Changed hold'),
                 ('5555A6','Changed hold'),('555641','Missed the next advance'))
        for pc,message in changes:
            rows=names.read(self.d,2,'WWWWWWWW')
            next(row for row in reversed(rows) if row[5]==pc)[5]='FFFFFF'
            with self.assertRaisesRegex(ValueError,message):
                names.holds(rows)

    def test_clock(self):
        v=m.clock(self.d,self.image)
        self.assertEqual(len(v['phases']['identical'])+len(v['phases']['whole']),76)
        self.assertEqual(v['phases']['separate'],[])
        with self.assertRaisesRegex(ValueError,'trace.tsv'):
            m.s.compare_clock(self.d,self.image)

    def test_keyboard_and_forest(self):
        self.assertEqual(m.wide.forest(self.d,candidate=m.SHA),dict(frames=54517,shots=104))
        v=m.s.check_camp(self.d,self.image)
        self.assertEqual((v['joins'],len(v['routes'])),(64,6))

    def test_ledger(self):
        from tools import rowan_build
        base=sm.script_progress.translated(rowan_build.build())
        report=sm.assemble(self.d,self.d/'extra',m.SHA,base,throne=True,audience='julian')
        self.assertEqual(report,json.loads((sm.ROOT/'magnolia-first/records.json').read_text()))
        self.assertEqual(report['stats']['records'],257)
        self.assertEqual([v[0]for v in report['events'][0xb59]['translated']][-4:],[71620,71632,71640,71644])
        self.assertEqual(len(report['events']),3072)
        with self.assertRaisesRegex(ValueError,'Unknown audience'):
            sm.ledger(base,True,'wrong')


class CommandReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools import magnolia_guard as guard
        cls.g=guard
        cls.d=guard.TRIAL
        cls.im=guard.protected((m.ROOT/'test.sfc').read_bytes())

    def test_item_failure(self):
        with self.assertRaisesRegex(ValueError,'Changed balm/draw.tsv'):
            m.battle_items(m.ROOT,(m.ROOT/'test.sfc').read_bytes())
        bad=[]
        for name,*_ in m.s.h.h.larch.yew.items.cypress.battles():
            files=[(base/name/'draw.tsv').read_text().splitlines() for base in (m.s.ROOT/'guard',m.ROOT,self.d)]
            self.assertEqual(files[0],files[2])
            self.assertEqual(len(files[0]),len(files[1]))
            for before,after in zip(*files[:2]):
                if before==after:
                    continue
                self.assertIn('C2384F FD9A0D',before)
                self.assertEqual(after,before.replace(' 0003 0010',' 9A03 0010'))
                bad.append(name)
        self.assertEqual(sorted(bad),['balm','depetrifier','dust','panacea','stone','supreme'])

    def test_reader(self):
        self.assertEqual(self.im,(self.d/'test.sfc').read_bytes())
        self.assertEqual(self.g.guard((m.ROOT/'test.sfc').read_bytes()),(self.g.ROOT/'test.sfc').read_bytes())
        self.assertEqual(self.g.balanced((m.ROOT/'test.sfc').read_bytes()),(m.ROOT/'balanced/test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'command width'):
            self.g.protected(self.im)
        self.assertEqual(self.im[0x5bda84:0x5bda8a],bytes.fromhex('c220 24aa 3010'))
        for pc,target in ((0x5bdfcc,0x5bda8f),(0x5bdfcf,0x5bda9a)):
            self.assertEqual(self.im[pc],0x82)
            self.assertEqual(pc+3+int.from_bytes(self.im[pc+1:pc+3],'little',signed=True),target)

    def test_items(self):
        items=m.battle_items(self.d,self.im,candidate=self.g.FINAL)
        self.assertEqual(len(items),8)
        self.assertEqual(sum(x['frames']for x in items.values()),31)
        self.assertEqual(sum(x['data_files']for x in items.values()),988)

    def test_long_names(self):
        self.assertEqual(names.verify(self.d,candidate=self.g.FINAL),names.verify(m.ROOT))
        v=m.j.verify_combined(self.d,m.wide.CART.read_bytes(),candidate=self.g.FINAL)
        self.assertEqual(v['pause'],[73977,74000])
        for file in ('boss.z','field.tsv','boss.tsv','battle.tsv','trace.tsv'):
            self.assertEqual((self.d/'trial'/file).read_bytes(),(m.ROOT/'trial'/file).read_bytes())

    def test_forest(self):
        self.assertEqual(m.wide.forest(self.d,candidate=self.g.FINAL),dict(frames=54517,shots=104))
        self.assertEqual(m.s.check_camp(self.d,self.im)['joins'],64)
        self.assertEqual(m.s.verify_routes(self.d,self.im,candidate=self.g.FINAL)['army'],19700)

    def test_approved_clock(self):
        v=m.clock(self.d,self.im)
        self.assertEqual(sum(map(len,v['phases'].values())),76)
        self.assertEqual(v['minutes'],[0,1,2,9,59])

    def test_spells(self):
        v=m.wide.spell_checks(self.d/'live',m.wide.CART.read_bytes(),self.im,candidate=self.g.FINAL)
        prev=json.loads((m.ROOT/'spells/results.json').read_text())
        self.assertEqual((v['count'],v['pairs'],v['casts']),(42,116,57))
        for row in prev['cases']:
            if row['slot'] in ('AA','B1'):
                self.assertEqual(row['shifts'][0],['C2384F',546])
                row['shifts'][0][1]+=2
        self.assertEqual(json.loads(json.dumps(v)),prev)
        sub='trial/assisted/cc/slots.tsv'
        self.assertNotEqual((m.ROOT/'spells'/sub).read_bytes(),(m.ROOT/'balanced/spells'/sub).read_bytes())
        self.assertEqual((m.ROOT/'spells'/sub).read_bytes(),(self.d/'live'/sub).read_bytes())

    def test_safety(self):
        v=m.s.safety(self.d/'safety',self.im,audience='julian')
        self.assertEqual(v['routing']['audience_marks'],167)
        self.assertEqual(v['saves']['reloads'],27)
        self.assertEqual(v['player']['imports'],6)
        self.assertEqual(len(v['boot']),12)

    def test_menus(self):
        v=m.s.menu_results(self.d,self.im,candidate=self.g.FINAL)
        self.assertEqual(sum(row['frames']for row in v.values()),1012)
        self.assertEqual(sum(row['states']for row in v.values()),7623)
