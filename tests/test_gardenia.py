import json
import re
import unittest
from tools import gardenia as g,gardenia_check as proof,gardenia_cold as iris


class Gardenia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.parent()
        cls.info=g.event(cls.base)
        cls.cart=g.build(cls.base)

    def test_checked_slots_and_sources(self):
        self.assertEqual(g.SHA,g.r.sha(self.cart))
        self.assertEqual(set(g.NATIVE),set(self.info['events']))
        self.assertEqual(len(g.NATIVE),12)
        self.assertEqual((len(g.RECORDS),len(set(g.RECORDS)),len(set(self.info['marks']))),(31,31,114))
        self.assertEqual(len(set(label for rows in g.GROUPS.values()for _,label in rows)),18)
        self.assertEqual(self.cart[0x5dcf30:0x5dcf32],g.h('f999'))
        ledger=json.loads((g.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(g.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        records=g.source(self.base)
        self.assertEqual(sorted(records),g.RECORDS)
        positions=set()
        for key,(lo,hi)in g.NATIVE.items():
            self.assertFalse(ledger['events'][key]['translated'])
            self.assertEqual(self.base[lo:hi],self.cart[lo:hi])
            start,end=self.info['events'][key]
            self.assertEqual(g.engine.event_direct.SLOT.unpack_from(self.cart,g.home.slot(key)),
                             (start&65535,0x53,end&65535))
            # Strip each marked English block, compare the remaining SFC
            # commands byte by byte including skips, waits and choice tables.
            native=bytearray()
            cursor=lo
            for line,_ in g.GROUPS[key]:
                pos,stop,_=records[line]
                native.extend(self.base[cursor:pos-1])
                cursor=stop
            native.extend(self.base[cursor:hi])
            commands=bytearray()
            cursor=start
            while cursor<end:
                if cursor not in self.info['marks']:
                    commands.append(self.cart[cursor])
                    cursor+=1
                    continue
                positions.add(cursor)
                self.assertIn(self.cart[cursor],range(0x50,0x60))
                cursor+=1
                self.assertGreaterEqual(self.cart[cursor],128)
                while self.cart[cursor]>=128:
                    cursor+=1
            self.assertEqual(commands,native)
        self.assertEqual(positions,set(self.info['marks']))

    def test_rejection(self):
        for position in (0x539230,0x5399f9,0x53b030,0x53a7b8,0x5dcf30,0x6ac286,g.home.slot(0x91b)):
            corrupt=bytearray(self.base)
            corrupt[position]^=1
            with self.assertRaisesRegex(ValueError,'Wrong government'):
                g.event(corrupt)
        bad=bytearray(self.base)
        bad[g.source(self.base)[54072][0]]^=1
        with self.assertRaisesRegex(ValueError,'Different SFC choice'):
            g.source(bad)
        with self.assertRaisesRegex(ValueError,'bearing or width'):
            list(g.blocks('WWWWWWWWWWWWWWWW'))

    def test_cursor_and_pixel_guard(self):
        im=proof.pixels(proof.ROOT/'trial/castle-3/t137075.png')
        proof.lettering(im,'castle',3)
        with self.assertRaisesRegex(ValueError,'selection'):
            proof.lettering(im,'castle',2)
        im.putpixel((152,23),(255,255,255))
        with self.assertRaisesRegex(ValueError,'ink'):
            proof.lettering(im,'castle',3)

    def test_paired_evidence(self):
        data=proof.verify()
        self.assertEqual((data['frames'],data['pictures'],data['transient']),(46730,250,76))
        self.assertEqual(len(data['cases']),39)
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual(g.r.sha(dict(iris.images())['trial']),iris.IRIS)
        joined=iris.verify()
        self.assertEqual((joined['cold'],joined['assisted'],joined['screens']),(136827,39,125))
        self.assertEqual(joined,json.loads((iris.ROOT/'results.json').read_text()))
        for root in (proof.ROOT,iris.ROOT):
            html=(root/'index.html').read_text()
            for url in re.findall(r'(?:src|href)="([^"]+)"',html):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',html)
                else:
                    self.assertTrue((root/url).is_file(),url)
