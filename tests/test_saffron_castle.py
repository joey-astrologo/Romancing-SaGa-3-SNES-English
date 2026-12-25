from html.parser import HTMLParser
import json
from unittest import TestCase
from unittest.mock import patch

from tools import saffron_castle as study

s=study.s
r,root=s.r,s.ROOT


class CastleCase(TestCase):
    def test_routes(self):
        report=json.loads((root/'castle.json').read_text())
        for layout in ('A','C'):
            with self.subTest(layout=layout):
                data=study.verify(layout)
                self.assertEqual(json.loads(json.dumps(data)),report[layout])
                self.assertEqual(data['pauses'][-2:],[(109200,109310),(109373,109500)])
                self.assertEqual(data['reading']['presses'],16)
                self.assertEqual(len(data['reading']['names']),10)
                self.assertEqual(data['rows'],39)
                self.assertEqual(data['street'],803)

    def test_reject_earlier_one_frame_shift(self):
        base=s.road.parent()
        gate=s.castle.gate_info(s.castle.gate(base,'A'))
        visit=s.castle.compile_visit(base,native=True)
        info=s.victory.compile_event(s.a.read(),paired=True)
        info['pauses']=[0x53362f,0x5336e4]
        with self.assertRaisesRegex(ValueError,'Victory confirmation shifted|Victory cue shifted'):
            study.compare(root/'paired/control',root/'joined/A',gate,visit,s.events(base)+[info])

    def test_wrong_link_and_overflow(self):
        base=s.a.read()
        v=s.victory
        info=v.compile_event(base,paired=True)
        self.assertEqual(len(info['marks']),54)
        self.assertEqual(info['pauses'],[0x533626,0x5336de])
        with self.assertRaisesRegex(ValueError,'welcome fallback'):
            s.link(base,info)
        with self.assertRaisesRegex(ValueError,'combined cue'):
            v.compile_event(base,6,paired=True)
        with self.assertRaisesRegex(ValueError,'Victory overflow'):
            v.compile_event(base,delay=16)
        with patch.dict(v.TOKENS,{'Mikhail':(v.TOKENS['Mikhail'][0],'4a05','00000000')}):
            with self.assertRaisesRegex(ValueError,'Changed substitution'):
                v.compile_event(base,paired=True)

    def test_new_allocations(self):
        v=s.victory
        data=s.a.read()
        for pc in (v.BITMAP,v.CODE,v.START,0x3b5043,0x5ec044,s.road.g.f.TABLE+5*0x4e2):
            bad=bytearray(data)
            bad[pc]^=1
            image=bytes(bad)
            with self.subTest(pc=hex(pc)),patch.object(s.a,'SHA',r.sha(image)),self.assertRaises(ValueError):
                v.compile_event(image,paired=True)

    def test_gallery(self):
        links=[]
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                links.extend(value for key,value in attrs if key in ('src','href'))
        Links().feed((root/'castle.html').read_text())
        self.assertEqual(sum(path.endswith('.png') for path in links),84)
        self.assertIn('castle.json',links)
        for link in set(links):
            self.assertTrue((root/link).is_file(),link)
