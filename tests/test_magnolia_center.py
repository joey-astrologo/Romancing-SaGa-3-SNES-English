"""The ten-pixel threshold, in-place masks, exact return and Mesen evidence."""
from unittest import TestCase,skipUnless
from tools import magnolia_center as c


class CenteredSpells(TestCase):
    def test_threshold_and_odd_pixels(self):
        cases={i:dict(left=a,right=b,mark=91)for i,(a,b) in
               enumerate([(15,6),(6,15),(16,6),(6,16),(6,17),(17,6),(36,31)])}
        self.assertEqual(c.selection(cases),{2:86,3:96,4:96,5:85})
        self.assertEqual(len(c.LABELS),14)
        self.assertNotIn(0xc6,c.LABELS)

    def test_wrong_input(self):
        with self.assertRaisesRegex(ValueError,"protected slot"):
            c.apply(b"")

    @skipUnless(c.CART.exists(),"requires protected slot trial")
    def test_reversible_overlay(self):
        image=c.CART.read_bytes()
        edits=c.edits(image)
        centered=c.apply(image)
        self.assertEqual(c.r.sha(centered),c.SHA)
        self.assertEqual(len(edits),42)
        self.assertEqual(centered[0x5bdf98:0x5bdfe0],image[0x5bdf98:0x5bdfe0])
        self.assertEqual(centered[0x5bf000:c.FIRST],image[0x5bf000:c.FIRST])
        for (addr,data),(end,_)in zip(edits,edits[1:]):
            self.assertLessEqual(addr+len(data),end)
        self.assertTrue(all(0x5b5900<=addr<addr+len(data)<=0x5c0000 for addr,data in edits))
        reverse=[(addr,image[addr:addr+len(data)])for addr,data in edits]
        self.assertEqual(c.m.yew.join(centered,centered,reverse),image)
        with self.assertRaisesRegex(ValueError,"protected slot"):
            c.apply(centered)

    @skipUnless(c.CART.exists(),"requires protected slot trial")
    def test_all_tile_column_writes(self):
        """Execute only the generated LDA/STA pairs on the relocated title."""
        image=c.CART.read_bytes()
        source=c.matrix.sw.SOURCE
        names=source.names(source.CART.read_bytes())
        for k,(_,x,n,_,old,new)in c.LABELS.items():
            name=names[k]["name"]
            with self.subTest(name=name):
                tail=c.tail(image,k,name)
                ret=tail[23]+(tail[27]<<8)+(tail[28]<<16)+1
                self.assertEqual(ret,c.entry(k)+34)
                self.assertEqual(tail[-6:],bytes.fromhex("68285c37ccc2"))
                actual=bytearray(c.strip(k,name,new))
                # The native mark temporarily occupies the original position.
                for y in c.MARK:
                    p=c.at(old-x,y,n)
                    actual[p:p+2]=b"\xff\x00"
                code=tail[34+53+4:-6]
                writes=set()
                while code:
                    if code[0]==0xa9:
                        word,code=code[1:3],code[3:]
                        continue
                    self.assertEqual(code[0],0x8f)
                    dest=int.from_bytes(code[1:4],"little")-0x7ea800-2*x
                    row,offset=divmod(dest,512)
                    self.assertLess(offset,n)
                    self.assertIn(row,(0,1))
                    p=row*n+offset
                    actual[p:p+2]=word
                    writes.add(p)
                    code=code[4:]
                self.assertEqual(len(writes),18)
                self.assertEqual(bytes(actual),c.strip(k,name,new,punctuation=True))

    @skipUnless((c.ROOT/"results.json").exists(),"requires centered captures")
    def test_actual_pairs(self):
        evidence=c.verify()
        self.assertEqual(evidence["summary"],dict(comparisons=38,distinct=14,casts=19,
            frames=43521,video=1278,blank_changes=396,max_blank=24,max_delay=1714))
        self.assertEqual(len(evidence["retained"]),28)
        self.assertEqual(evidence["retained"]["C6"]["margins"],[36,31])
        sample={v["slot"]:v for v in evidence["cases"] if v["cast"]}
        self.assertEqual(sample["AD"]["after"],[24,24])
        self.assertEqual(sample["C8"]["after"],[36,37])
        self.assertEqual(sample["BA"]["scanlines"],[[223,223],[16,18]])
        self.assertTrue(all(0<=v["after"][1]-v["after"][0]<=1 for v in sample.values()))
