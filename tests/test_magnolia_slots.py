"""Battle menu position, visual evidence and margin guards."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
import shutil

from tools import magnolia_slots as m

PROOF=m.ROOT/"proof"


class MagnoliaSlots(TestCase):
    def test_bad_parent(self):
        with self.assertRaisesRegex(ValueError,"Expected Magnolia"):
            m.edits(b"")

    def test_tiles(self):
        values=m.bubble()
        self.assertEqual(len(values),352)
        self.assertTrue(all(a^b==255 for a,b in zip(values[::2],values[1::2])))
        pixels={(136+x,y)for y in range(16)for x in range(88)
                if values[y//8*176+x//8*16+(y%8)*2]&(128>>(x%8))}
        self.assertEqual((min(x for x,_ in pixels),max(x for x,_ in pixels)),(170,214))
        self.assertEqual(len(pixels),len(m.magic.a.letters("Sunshine")))

    @skipUnless(m.CART.is_file(),"requires the private Magnolia trial")
    def test_overlay(self):
        src=m.CART.read_bytes()
        edits=m.edits(src)
        self.assertEqual(len(edits),8)
        self.assertTrue(all(0x5b5000<=at<at+len(chunk)<=0x5bf360 for at,chunk in edits))
        result=m.apply(src)
        self.assertEqual(m.r.sha(result),m.SHA)
        self.assertEqual(result[0x5bda80:0x5bf000],src[0x5bda80:0x5bf000])
        self.assertEqual(m.yew.join(result,result,[(p,src[p:p+len(s)])for p,s in edits]),src)
        with self.assertRaisesRegex(ValueError,"Expected Magnolia"):
            m.apply(result)

    @skipUnless((PROOF/"results.json").exists(),"requires the private position captures")
    def test_evidence(self):
        result=m.verify(PROOF)
        self.assertEqual(sum(s["frames"]for s in result.values()),11750)
        self.assertEqual(sum(s["video"]["samples"]for s in result.values()),235)
        self.assertEqual(sum(s["video"]["writes"]for s in result.values()),6698)
        self.assertEqual(result["none"]["victory"],12125)
        self.assertEqual(result["none"]["mp"],[5,4])
        self.assertEqual(result["wind"]["mp"],[6,5])
        self.assertIsNone(result["wind"]["victory"])

    @skipUnless((PROOF/"results.json").exists(),"requires the private position captures")
    def test_unrelated_video_change(self):
        with TemporaryDirectory()as tmp:
            target=Path(tmp)/"none"
            shutil.copytree(PROOF/"trial/none",target)
            f=target/"layer.bin"
            original=f.read_bytes()
            f.write_bytes(original[:-1]+bytes([original[-1]^1]))
            with self.assertRaisesRegex(ValueError,"visible frame"):
                m._layers(PROOF/"control/none",target,"none")

    @skipUnless((m.CART.parent/"spells/results.json").is_file(),"requires Magnolia spells")
    def test_margins(self):
        examples=m.audit()
        self.assertEqual(len(examples),42)
        self.assertEqual(sum(e["delta"]!=0 for e in examples.values()),29)
        for e in examples.values():
            self.assertLessEqual(abs(e["left"]-e["right"]+2*e["delta"]),1)
        self.assertEqual([examples[0xc6][k]for k in ("left","right","delta")],[36,31,-3])
        self.assertEqual(examples[0xc8]["delta"],-20)
        self.assertEqual(examples[0xc3]["delta"],0)
        with self.assertRaisesRegex(ValueError,"Letter or punctuation"):
            m.measure(examples[0xc6]["image"],"Squall")

    @skipUnless((PROOF/"results.json").exists(),"requires the private position captures")
    def test_review(self):
        with TemporaryDirectory()as tmp:
            root=Path(tmp)
            self.assertEqual(m.review(PROOF/"trial/none/speech.png",folder=root),[29,20])
            page=(root/"review.html").read_text()
            self.assertEqual(page.count("<article "),43)
            self.assertEqual(page.count("B · Centered mockup"),86)
            self.assertIn("Sunshine · Julian",page)
            self.assertIn("Sunshine · Thomas",page)
