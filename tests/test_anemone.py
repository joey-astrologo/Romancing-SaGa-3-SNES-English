import json
import re
import unittest
from tools import anemone as a, anemone_report as report, anemone_stage as stage


class Anemone(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        page=report.render()
        self.assertEqual((a.ROOT/'index.html').read_text(),page)
        self.assertEqual((a.ROOT/'review.html').read_text(),report.gallery()+'</main>')
        for link in re.findall(r'(?:src|href)="([^"]+)"',page):
            if not link.startswith('#'):
                self.assertTrue((a.ROOT/link.split('#')[0]).is_file(),link)
        self.assertEqual(page.count('<img '),30)

    def test_scope(self):
        base=a.petunia.read()
        image=a.read()
        touched={n for n in range(3072)if image[a.f.slot(n):a.f.slot(n)+5]!=base[a.f.slot(n):a.f.slot(n)+5]}
        self.assertEqual(touched,{0x57c,0x57d,0x57e})
        self.assertEqual(base[0x3b8370:0x3b845d],image[0x3b8370:0x3b845d])
        self.assertEqual(base[0x3cd8f2:0x3cdbab],image[0x3cd8f2:0x3cdbab])
        info=a.wrong_way(base)
        lo,hi=info['events'][0x57e]
        move=base[0x3b8455:0x3b845d]
        self.assertEqual(image[lo:hi].count(move),1)
        self.assertEqual(image.index(move,lo,hi)+len(move),info['marks'][7])
        self.assertEqual(image[lo:hi].count(0x24),1)
        self.assertEqual(len(a.event(base)['paths']),8)
        self.assertEqual(len(a.gate(base)['pauses']),3)
        for addr in (0x3b8429,0x3b83bc,0x3cd8f2,0x3cdb91,0x3cdb9f):
            changed=bytearray(base)
            changed[addr]^=1
            with self.assertRaises(ValueError):
                a.source(changed)

    def test_patch(self):
        dest=stage.patch.latest.DEST
        rom=(dest/'RS3-English-Anemone-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Anemone-ExHiROM.ips').read_bytes()
        self.assertEqual(rom,a.read())
        self.assertEqual(a.r.sha(patch),a.IPS)
        self.assertEqual(stage.patch.apply(a.r.rom_bytes(),patch),rom)
