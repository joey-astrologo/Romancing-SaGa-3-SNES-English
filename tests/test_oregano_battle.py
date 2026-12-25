"""Guard, timing and integrated evidence for the two Rapid Volley presentations."""
from unittest import TestCase,skipUnless
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import oregano_battle as o, oregano_battle_routes as routes


def destination(*,bank=0xfd,origin=0x105,width=5,actor=0x1579):
    """Follow the actual long handler's load, compare, mask and branch instructions."""
    code=dict(o.recipe(o.PARAMS))[0x60d200]
    assert code[:3]==bytes.fromhex('c23048')
    dp={0xac:bank,0x7e:origin,0x80:width,0x9e:actor}
    pc=3
    while pc<len(code):
        op=code[pc]
        if op==0xa5:
            a=dp[code[pc+1]]
            pc+=2
        elif op in (0x29,0xc9):
            word=int.from_bytes(code[pc+1:pc+3],'little')
            if op==0x29:
                a&=word
            else:
                zero=a==word
            pc+=3
        elif op in (0xf0,0xd0):
            pc+=2+(code[pc+1] if zero==(op==0xf0) else 0)
        elif op==0x4c:
            return 0x600000+int.from_bytes(code[pc+1:pc+3],'little')
        elif code[pc:pc+3]==bytes.fromhex('68285c'):
            return int.from_bytes(code[pc+3:pc+6],'little')
        else:
            raise AssertionError(f'unexpected instruction {op:02x}')


class RapidVolley(TestCase):
    def test_action_guards(self):
        self.assertEqual(destination(),0x60d280)
        self.assertEqual(destination(actor=0x156a,bank=0x34fd),0x60d380)
        for bad in (dict(origin=0x104),dict(bank=0xfe),dict(width=6),dict(actor=0x154c),
                    dict(actor=0x157a),dict(actor=0x156a,width=4)):
            with self.subTest(**bad):
                self.assertEqual(destination(**bad),0x5e6216)

    def test_mastery_gate(self):
        parts=dict(o.recipe(o.PARAMS))
        self.assertEqual(0x5eee73+parts[0x5eee72][0],0x5eeec8)
        check=parts[0x5eeec8]
        self.assertEqual(check[:3],bytes.fromhex('c983d0'))
        self.assertEqual(check[4:12],bytes.fromhex('c220a580c90700d0'))
        for i in (3,12):
            self.assertEqual(0x5eeec8+i+1+check[i]-256,0x5eee67)
        self.assertEqual(check[13:],bytes.fromhex('a90ff84ce0f7'))
        self.assertEqual(parts[0x5ef810],bytes.fromhex('5c08d660'))
        self.assertEqual(len(parts[0x60d400]),448)

    def test_reject_other_pixels(self):
        before=bytes(256*224*2)
        for mastery in (True,False):
            with self.assertRaisesRegex(ValueError,'Unrelated changes'):
                o._picture(before,before[:-1]+b'x',mastery,False)

    @skipUnless((o.p.j.FINAL/'test.sfc').is_file(),'private Marjoram image required')
    def test_protected_slots(self):
        image=o.p.j.read()
        self.assertEqual(o.r.sha(o.apply(image)),o.SHA)
        for pos in (0x3d2cde,0x3d9add,0x5e62e1,0x5e66a0,0x5eee72,0x5ef810,0x60d200,0x60d400,0x20d608):
            broken=bytearray(image)
            broken[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                o.apply(broken)

    @skipUnless((o.PARSLEY/'results.json').exists(),'private Parsley recordings required')
    def test_pairs(self):
        report=o.parsley()
        rows=[report[k]for k in ('ellen','sarah','monika')]
        self.assertEqual([r['visible'] for r in rows],[34,78,0])
        self.assertEqual([r['final_bytes'] for r in rows],[0,441,0])
        self.assertEqual(sum(r['party']for r in rows),107190)
        self.assertEqual(sum(r['video']for r in rows),84903)
        self.assertEqual(sum(r['sampled']for r in rows),440)
        self.assertEqual(o.standalone()['sarah'],report['sarah'])

    @skipUnless((routes.p.parent.FINAL/'routes/ellen/core.json').exists(),'private Oregano route required')
    def test_changed_capture(self):
        from shutil import copyfile
        with TemporaryDirectory()as tmp,patch.object(routes.p,'FINAL',Path(tmp)):
            folder=Path(tmp)/'routes/ellen'
            folder.mkdir(parents=True)
            for f in (routes.p.parent.FINAL/'routes/ellen').iterdir():
                if f.suffix in ('.z','.png','.json','.tsv'):
                    copyfile(f,folder/f.name)
            (folder/'sha256.txt').write_text(routes.p.SHA)
            self.assertEqual(len(routes.verify(folder)),48)
            for name in ('states.z','trace.tsv','profile.png'):
                path=folder/name
                original=path.read_bytes()
                path.write_bytes(original[:-1])
                with self.subTest(file=name),self.assertRaisesRegex(ValueError,name):
                    routes.verify(folder)
                path.write_bytes(original)

    @skipUnless(all((routes.p.FINAL/key/'sha256.txt').exists()for key in routes.MANIFEST),
                'private Parsley route recordings required')
    def test_full_coverage(self):
        summary=routes.all_routes()
        self.assertEqual(len(summary),9)
        self.assertEqual(sum(summary.values()),369)
