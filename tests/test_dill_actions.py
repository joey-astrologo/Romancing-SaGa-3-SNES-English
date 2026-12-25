"""Spoken titles and timing on the two recorded Loanne encounters."""
import json
from shutil import which
from unittest import TestCase,skipUnless

from tools import dill_actions as d


def dispatch(src,actor,origin,width,bank=0xfd,caller=0xc2cc1d):
    """Step the guard bytes up to either the mark routine or the old JML."""
    data=d.reader()
    a=src
    pc=0
    dp={0xac:0xe000|bank,0xaa:src,0x9e:actor,0x7e:origin,0x80:width}
    for _ in range(50):
        op,v=data[pc:pc+2]
        word=int.from_bytes(data[pc+1:pc+3],"little")
        if op==0x5c:
            assert a==src and data[pc:pc+4]==bytes.fromhex("5c46e5d9")
            return None
        if op==0x20:
            assert data[pc+3]==0x4c and data[word-0xf900:word-0xf900+5]==bytes.fromhex("a936cc8306")
            return int.from_bytes(data[pc+4:pc+6],"little")
        if op==0x4c:
            pc=word-0xf900
        elif op==0xea:
            pc+=1
        elif op in (0xf0,0xd0):
            pc+=2+((v if v<128 else v-256)if zero==(op==0xf0)else 0)
        elif op in (0xc9,0x89,0x29):
            if op==0x29:
                a&=word
            zero=a==word if op==0xc9 else (a&word)==0
            pc+=3
        elif op in (0xa3,0xa5):
            a=dp[v] if op==0xa5 else (caller>>(8*(v-4)))&65535
            pc+=2
        else:
            raise AssertionError(hex(op))
    raise AssertionError("No terminal branch")


class DillActions(TestCase):
    @skipUnless(which("wla-65816")and which("wlalink"),"requires WLA-DX")
    def test_guard(self):
        for i,row in enumerate(d.META):
            args=row[:4]
            expected=(0xfa00,0xfa60,0xfac0,0xfea0)[i]
            self.assertEqual(dispatch(*args),expected)
            for j in range(4):
                altered=list(args)
                altered[j]+=1
                self.assertIsNone(dispatch(*altered))
            self.assertIsNone(dispatch(*args,bank=0xfe))
            for caller in (0xc2cc1c,0xc2cc1e,0xc3cc1d):
                self.assertIsNone(dispatch(*args,caller=caller))
        self.assertIsNone(dispatch(0x28ec,0x153d,0x0d0e,7))
        for src in range(65536):
            if src!=0x28ec:
                self.assertIsNone(dispatch(src,0x153d,0x0912,7))

    def test_bold(self):
        self.assertEqual([d.margins(i)for i in range(4)],[(26,27),(48,49),(42,42),(26,27)])
        for row in d.META:
            data=d.tiles(row)
            expected=d.points(row[4],row[7])
            self.assertEqual(len(data),2*row[9])
            self.assertTrue(all((a^b)==255 for a,b in zip(data[::2],data[1::2])))
            actual={(row[8]+x,y)for x in range(row[9]//2) for y in range(16)
                    if data[(y//8)*row[9]+x//8*16+2*(y%8)]&(128>>(x%8))}
            self.assertEqual(actual,expected)
            self.assertEqual({y for x,y in actual if x==row[7]},{3,4,5,6,7,8,9,11,12})
            self.assertEqual(max(x for x,y in actual if x<row[7]),row[7]-4)
        self.assertEqual(d.tiles(d.META[0]),d.tiles(d.META[3]))

    def test_frames(self):
        self.assertEqual(len(d.VISIBLE),428)
        self.assertEqual([list(d.SLOTS.values()).count(k)for k in range(4)],[1,1,7,4])
        self.assertEqual(d.VISIBLE[66281],66270)
        self.assertTrue(set(d.VISIBLE)<=set(d.STEPS))
        self.assertTrue(all(t in d.STEPS for start,last in d.RESIDUE for t in range(start,last+1)))

    @skipUnless((d.s.FINAL/"test.sfc").exists(),"requires private Sage")
    def test_overlay(self):
        base=d.parent()
        trial=d.apply(base)
        self.assertEqual(d.r.sha(trial),d.SHA)
        self.assertEqual(d.pair_images(base,trial),(base,trial))
        chunks=d.edits(base)
        self.assertEqual(chunks[0],(0x2a0fc1,bytes.fromhex("c220a5aa5c00f95e")))
        self.assertTrue(all(0x5ef900<=p<p+len(data)<=0x5eff00 for p,data in chunks[1:]))
        self.assertTrue(all(p+len(data)<=q for (p,data),(q,_)in zip(chunks,chunks[1:])))
        self.assertEqual(trial[0x5ed800:0x5eee00],base[0x5ed800:0x5eee00])
        with self.assertRaises(ValueError):
            d.apply(trial)
        with self.assertRaises(ValueError):
            d.pair_images(base,base)

    @skipUnless((d.s.FINAL/"test.sfc").exists(),"requires private Sage")
    def test_refuse_occupied_region(self):
        image=bytearray(d.parent())
        for pos in (0x2a0fc1,0x2cc1a,0x19e546,0x5ef900,0x1efe45,0x3d28ec,0x3d2bd0,0x3d2b6c,0x3d9b25):
            image[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                d.guard(image)
            image[pos]^=1
        image[0x614000:0x614004]=bytes.fromhex("22e5fb5e")
        with self.assertRaisesRegex(ValueError,"reference"):
            d.guard(image)

    def check_recording(self,folder,old,new):
        report=d.verify(folder,old,new)
        self.assertEqual(report,json.loads((folder/"results.json").read_text()))
        self.assertEqual((report["samples"],report["battle"],report["field"]),(7849,68481,24851))
        self.assertEqual((report["casts"],report["pictures"],report["temporary"]),(13,428,3217))
        self.assertEqual(report["memory"],d.MEMORY)
        self.assertEqual((folder/"index.html").read_text().count('src="data:image/png;base64,'),8)
        return report

    @skipUnless((d.STUDY/"results.json").is_file(),"requires standalone Khalid comparison")
    def test_sage(self):
        self.check_recording(d.STUDY,d.parent(),d.apply(d.parent()))

    @skipUnless((d.STUDY/"spells/assisted/cb/speech.png").is_file(),"requires four Mesen controls")
    def test_mesen(self):
        self.assertEqual(d.spell_check(),{"Wind Dart":2800,"Libation":2800,"Water of Life":2800,
                                          "Ray of Hope":1626})

    def check_campaign(self,root,x,y):
        self.assertEqual(d.reunion(root),437)
        report=self.check_recording(root/"combat",x,y)
        self.assertEqual(d.palace(root,root/"combat",x,y,proof=report),
                         ["boss.tsv","boss.z","field.tsv","strike.png"])

    @skipUnless((d.r.WORK/"dill/wide/combat/results.json").is_file(),"requires earlier Dill trial")
    def test_earlier(self):
        from tools import dill
        root=dill.FIRST
        x,y=(root/"no_battle.sfc").read_bytes(),(root/"test.sfc").read_bytes()
        self.assertEqual(d.r.sha(x),"13858d65922fe47648e8dfe315d7d7f1b1399440900dd7c7116c0cdefd7c792b")
        self.assertEqual(d.r.sha(y),dill.REJECTED)
        self.check_campaign(root,x,y)

    @skipUnless((d.r.WORK/"dill/aligned/combat/results.json").is_file(),"requires aligned Dill")
    def test_combined(self):
        from tools import dill
        self.check_campaign(dill.FINAL,dill.read("no_battle"),dill.read())
