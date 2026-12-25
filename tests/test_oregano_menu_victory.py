import unittest

from tools import oregano_menu_victory as v


class ArmyNotice(unittest.TestCase):
    def test_active_classes(self):
        self.assertEqual([n for n in sorted(set(v.POOL)) if (n^v.ACTOR[0])&0xf5==0xb1],[32,42])
        for n in v.POOL:
            for c in v.name_entry.CODES.values():
                self.assertNotEqual((n^c)&0xf5,0xb1)
        self.assertEqual(len(set(v.POOL)),11)

    def test_script(self):
        script,ptr,_=v.art()
        self.assertEqual(len(script),len(v.RAW))
        self.assertEqual(script[:2],b'\x3c\x01')
        self.assertEqual(script.index(bytes.fromhex('25602f')),v.RAW.index(bytes.fromhex('25602f')))
        self.assertEqual(script[-2:],v.RAW[-2:])
        self.assertEqual(script[0x26],0x38)
        self.assertEqual(sum(any(ptr[j:j+2])for j in range(0,len(ptr),2)),29)

    @unittest.skipUnless((v.rosemary.FINAL/'test.sfc').exists(),'Local Rosemary cartridge')
    def test_overlay(self):
        x=v.rosemary.read()
        self.assertEqual(v.r.sha(v.apply(x)),v.SHA)
        for p in (0x69a100,0x68bc9b,v.SOURCE,0x2fd53c,0x68d026):
            data=bytearray(x)
            data[p]^=1
            with self.assertRaises(ValueError):
                v.apply(bytes(data))

    @unittest.skipUnless((v.ROOT/'paired/trial/fallback.tsv').is_file(),'Local strategy replays')
    def test_paired(self):
        x=v.rosemary.read()
        result=v.verify(v.ROOT/'paired',x,v.apply(x))
        self.assertEqual((result['field'],result['battle'],result['fallback']),(49130,19700,2521))
