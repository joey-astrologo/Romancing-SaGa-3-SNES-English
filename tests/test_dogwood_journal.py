"""SFC-specific objectives and the isolated Steam title on Dogwood."""
from tools import dogwood_journal as t
import unittest


class ObjectiveData(unittest.TestCase):
    def test_title_masks(self):
        self.assertEqual(t.r.sha(t.lettering()),'4d6e724a0259594d520c9a86428f61e7a7f80ab46bfb23ac8329bbb896e713b5')
        self.assertEqual(len(t.lettering()),640)
        self.assertEqual(t.lettering()[448:],bytes(192))

    def test_wrong_parent(self):
        with self.assertRaisesRegex(ValueError,'Dogwood'):
            t.edits(bytes(8<<20))

    @unittest.skipUnless(t.PARENT.exists() and (t.r.WORK/'rs3.sqlite').exists(),'Requires local Dogwood and Steam tables')
    def test_source_matches(self):
        data=t.audit(t.PARENT.read_bytes())
        self.assertEqual(data['ui'],[('進行しているイベント',[]),('続く',[])])
        self.assertEqual((data['strings'],data['messages'],data['titles']),(5475,5997,429))
        records=data['records']
        self.assertEqual([r['slot'] for r in records],list(range(36)))
        self.assertEqual(sum(len(r['conditions']) for r in records),37)
        self.assertFalse(any(r['matches'] for r in records))
        self.assertEqual(records[0]['jp'],'ゴドウィン男爵の反乱')
        self.assertEqual(records[0]['conditions'],['8113','81FF'])
        self.assertEqual(records[0]['related'],[(12,'ゴドウィン男爵反乱の報',t.LABEL)])
        self.assertEqual(records[3]['related'][0][2],'Masquerade Retrieved!')
        self.assertIn('叩',records[7]['jp'])
        self.assertIn('１億',records[14]['jp'])
        self.assertTrue(records[30]['jp'].startswith('青い'))
        self.assertEqual(len({r['jp'] for r in records[30:36]}),6)

    @unittest.skipUnless(t.PARENT.exists() and (t.r.WORK/'rs3.sqlite').exists(),'Requires local Dogwood and Steam tables')
    def test_display_only(self):
        a=t.PARENT.read_bytes()
        b=t.apply(a)
        self.assertEqual(t.r.sha(b),t.TRIAL)
        self.assertEqual([i for i,_ in t.edits(a)],[0x57c6e,0x5de000,0x5de100])
        self.assertEqual(b[t.TABLE:t.TABLE+936],a[t.TABLE:t.TABLE+936])
        self.assertEqual(b[0x57a6a:t.HOOK],a[0x57a6a:t.HOOK])
        self.assertEqual(b[t.HOOK+7:0x57cbc],a[t.HOOK+7:0x57cbc])
        self.assertEqual(b[0x3dfbea:0x3dfdc1],a[0x3dfbea:0x3dfdc1])
        for nibble in range(16):
            flags=bytearray(128)
            flags[0x40]=nibble
            expected=t.journal.select(a,flags)
            self.assertEqual(expected,t.journal.select(b,flags))
            self.assertEqual(expected[::2]==b'\0',nibble in (1,2,3,15))
        with self.assertRaisesRegex(ValueError,'Dogwood'):
            t.apply(b)

    @unittest.skipUnless((t.ROOT/'trial/blue/image.sha256').exists(),'Requires paired Mesen journal recordings')
    def test_playback(self):
        base=t.PARENT.read_bytes()
        report=t.verify(t.ROOT,base,t.apply(base))
        self.assertEqual(sum(r['rows'] for r in report.values()),96)
        self.assertEqual(sum(r['states'] for r in report.values()),4673)
        self.assertEqual(sum(r['beam'] for r in report.values()),5412)
        self.assertEqual({r['title_ready'] for r in report.values()},{130,133})
