import unittest
from tools import damson as b,damson_pub as u,field_inventory as audit,field_progress as progress


class PubReplies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.after=u.build(cls.before)

    def test_routes(self):
        self.assertEqual(u.r.sha(self.after),b.SHA)
        entries,_=u.town_choices.archive()
        self.assertEqual(u.callers(entries,0x49e),{0x6f9})
        self.assertEqual(len(u.callers(entries,0xb32)),16)
        self.assertEqual(len(u.PUBS),15)
        before=audit.spans(self.before)
        after=audit.spans(self.after)
        self.assertEqual(set(after)-set(before),set(u.PUBS))
        self.assertEqual({i:after[i] for i in before},before)
        for i,(old,_,_) in u.original(self.before).items():
            a,z=after[i]
            body=self.after[a:z]
            self.assertEqual(body[:10],u.h('45150d4e134515114e53'))
            self.assertEqual(body[10:22],old[:12])
            self.assertEqual(body[0x92:],old[12:])
            self.assertEqual(body[89:93],u.h('2b404e35'))
            self.assertEqual(body[144:146],u.h('2b30'))
            self.assertEqual(self.after[z],0)
        self.assertEqual(self.before[0x3a0000:0x3d0000],self.after[0x3a0000:0x3d0000])

    def test_all_layouts(self):
        _,_,pairs,_,data=b.review(self.after)
        self.assertEqual(len(pairs),45)
        self.assertEqual(sum(data[k]['pixels']for k in b.LABELS),19620)
        self.assertEqual(sum(data[k]['frames']for k in b.LABELS),9960)
        self.assertEqual(data['scan'],dict(selected=1265,candidates=69868,marked=67916))
        self.assertEqual(data['actors'],dict(actors=2699,events=910,commands=1485,sentinel=304,
                                             slots=488,helpers=54,numbered=4))

    def test_numbered_entries(self):
        groups=progress.original_inventory(set())
        self.assertEqual(len(groups['indexed']),784)
        self.assertEqual(len(groups['unconfirmed']),9)
        folder=audit.sinon(self.after)
        from PIL import Image,ImageChops
        old=audit.sinon(self.before)
        for tick,count in zip((1513,1563,1613,1663),(115,134,131,131)):
            name=f'{tick}.png'
            self.assertEqual(b.screen(folder/name),b.screen(old/name))
            self.assertEqual(len(b.screen(folder/name)[0]),count)
            with Image.open(folder/name) as a,Image.open(old/name) as z:
                delta=ImageChops.difference(a.convert('RGB'),z.convert('RGB'))
                # The lit candle above the window can flicker independently.
                delta.paste(0,(76,31,84,38))
                self.assertIsNone(delta.getbbox())

    def test_detect_new_actor(self):
        bad=bytearray(self.after)
        bad[0x3831c6]^=1
        with self.assertRaisesRegex(ValueError,'Changed map interactions'):
            audit.actor_audit(bad,progress.original_inventory(set()))

    def test_changed_caller(self):
        bad=bytearray(self.before)
        bad[0x3b3621]^=1
        with self.assertRaisesRegex(ValueError,'Pub call tree'):
            u.original(bad)
