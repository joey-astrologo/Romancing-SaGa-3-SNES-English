"""The shared Japanese reply has two different Steam readings."""
import unittest
from unittest.mock import patch

from tools import catalpa, myules_chase as c, myules_pub as pub


class MyulesChase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if c.SOURCE.exists():
            cls.base=c.SOURCE.read_bytes()
        else:
            from tools import dogwood_preview
            cls.base=dogwood_preview.build()
        cls.info=c.compile_event(cls.base)
        cls.image=c.build(cls.base)

    def test_guard_bytes_and_ranges(self):
        self.assertEqual(c.r.sha(self.image),c.SHA)
        self.assertEqual(self.info['events'],{0x8be:(0x535900,0x53593a),0x8d3:(0x53593b,0x535962),
                         0x8d4:(0x535963,0x53598a),0x8d5:(0x53598b,0x5359e0)})
        for n,(_,end) in self.info['events'].items():
            self.assertEqual(self.image[end],0)
            self.assertNotIn(end,self.info['bits'])
        self.assertEqual(len(self.info['marks']),22)
        self.assertEqual(c.p.x.markers(self.image),self.info['bits'])
        self.assertEqual(catalpa.add_scene(self.base,self.base,c)[0],self.image)

    def test_unchanged_second_contact_and_new_actor_gate(self):
        self.assertEqual(self.image[0x3c47ab:0x3c521a],self.base[0x3c47ab:0x3c521a])
        start=c.g.f.TABLE+5*0x8bf
        self.assertEqual(self.image[start:start+100],self.base[start:start+100])
        self.assertEqual(self.image[0x53598b:0x53598f],bytes.fromhex('33a9664e'))
        self.assertEqual(0x535990+self.image[0x53598f],self.info['marks'][16])

    def test_source_and_storage_guards(self):
        for addr in (c.START,0x540b21,0x3c47bf,c.g.f.TABLE+5*0x8d5):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                c.compile_event(damaged)
        with patch.object(c,'WORDS',(*c.WORDS[:-1],c.WORDS[3])):
            with self.assertRaisesRegex(ValueError,'Wrong speaker'):
                c.source()

    def test_tavern_and_stairs_are_disjoint(self):
        with_pub=catalpa.add_scene(self.image,self.base,pub)[0]
        with_chase=catalpa.add_scene(pub.build(self.base),self.base,c)[0]
        self.assertEqual(with_chase,with_pub)
        self.assertEqual(len(c.p.x.markers(with_pub)),1923)

    @unittest.skipUnless((c.ROOT/'routing/markers53/routes.bin').exists(),'Private emulator evidence')
    def test_all_eight_replies(self):
        result=c.verify()
        self.assertEqual(result['routing'],dict(slots=3072,bank53=1854,bank55=391,samples=229379))
        self.assertEqual(sum(v['frames'] for v in result['records'].values()),21440)
        self.assertEqual([v['ink']for v in result['records'].values()],[650,526,526,526,526,360,733,360])

    @unittest.skipUnless((c.ROOT/'trial/5/field.tsv').exists(),'Private assisted replay')
    def test_reject_wrong_speaker_and_depth(self):
        old,new=[c.read(c.ROOT/side/'5',digest,'5')for side,digest in [('control',c.g.JOINED),('trial',c.SHA)]]
        with self.assertRaisesRegex(ValueError,'speaker'):
            c.compare(old,new,6,self.info)
        new[19681-19640][8]='0'
        with self.assertRaisesRegex(ValueError,'depth'):
            c.compare(old,new,5,self.info)
