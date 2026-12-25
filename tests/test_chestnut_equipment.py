"""Private E01–03 before/after and spacing checks."""
import unittest
from tools import chestnut_equipment as t

ROOT=t.ROOT/'pairs'


class Equipment(unittest.TestCase):
    def test_parent_guard(self):
        with self.assertRaisesRegex(ValueError,'parent'):
            t.apply(bytes(4<<20))

    @unittest.skipUnless(t.PARENT.exists(),'Requires restored Chestnut')
    def test_ownership_and_digests(self):
        src=t.PARENT.read_bytes()
        for close,sha in ((False,t.SHA),(True,t.CLOSER)):
            img=t.apply(src,close)
            self.assertEqual(t.r.sha(img),sha)
            self.assertEqual(img[0x56714:0x567fe],src[0x56714:0x567fe])
            self.assertEqual(img[0x5cba8:0x5cc4d],src[0x5cba8:0x5cc4d])
            self.assertEqual(img[0x2dbfc0:0x2dc040],src[0x2dbfc0:0x2dc040])
            for p,data in t.edits(src,close):
                self.assertTrue(0x5591a<=p<0x56ee1 or 0x5dd000<=p<0x5de000 or p==0x5e0029)
                self.assertEqual(img[p:p+len(data)],data)
            with self.assertRaisesRegex(ValueError,'parent'):
                t.apply(img,close)

    @unittest.skipUnless(t.PARENT.exists(),'Requires restored Chestnut')
    def test_all_two_digit_pairs(self):
        src=t.PARENT.read_bytes()
        data=bytearray(65536)
        data[0x4320:0x47e0]=t.restore(src)
        for n in range(100):
            a,b=divmod(n,10)
            refs=(2+4*a if a else 0,2+4*b)
            for i,val in enumerate(refs):
                j=0xad90+2*i
                data[j:j+2]=bytes((val,32))
                data[j+64:j+66]=bytes((val+2 if val else 0,32))
            actual,_=t._video(data,src,False)
            mask=set()
            for x in (8,9):
                tile=actual[0xad80+x*2]
                if tile:
                    mask.update(t._mask(actual,x,22,tile))
            cell=bytes(data[0xad90:0xad94]+data[0xadd0:0xadd4])
            self.assertEqual(mask,{(128+x,350+y) for x,y in t.ash_digits.pixels(src,cell)})

    @unittest.skipUnless(t.PARENT.exists() and (ROOT/'limits/closer/8550.vram').exists(),'Local Mesen comparisons')
    def test_restoration_and_colors(self):
        base=t.PARENT.read_bytes()
        for name,runs in t.verify(ROOT,base).items():
            self.assertEqual(sum(r['states'] for r in runs.values()),7684)
            self.assertEqual(sum(r['waits'] for r in runs.values()),6736)
            self.assertEqual(sum(r['party'] for r in runs.values()),304)
            self.assertEqual(sum(r['video'] for r in runs.values()),528)
            self.assertEqual(sum(len(r['poses']) for r in runs.values()),54)
            self.assertEqual(runs['limits']['blank'],[253,242 if name=='closer' else 241])
            for mode in ('normal','weapon','limits'):
                for f in (8794,8880,9150,9420):
                    self.assertEqual((ROOT/mode/'control'/f'{f}.vram').read_bytes(),
                                     (ROOT/mode/name/f'{f}.vram').read_bytes())
        self.assertEqual(t.verify_shop(ROOT),1098)

    @unittest.skipUnless((ROOT/'limits/closer/8550.vram').exists(),'Local Mesen comparisons')
    def test_sign_masks_and_gaps(self):
        gaps=t.compare_signs(ROOT,write=False)
        self.assertEqual(gaps['normal/closer/8550'],[2,4])
        self.assertEqual(gaps['normal/closer/8640'],[2,2])
        for key,pair in gaps.items():
            if '/trial/' in key:
                self.assertEqual([n-4 for n in pair],gaps[key.replace('/trial/','/closer/')])

    @unittest.skipUnless(t.PARENT.exists() and (ROOT/'shoulder/trial/image.sha256').exists(),
                         'Local six-member shoulder recording')
    def test_shoulder_wrap(self):
        result=t.verify_switch(ROOT,t.PARENT.read_bytes())
        self.assertEqual([row[1:] for row in result['panels']],[
            ('Katarina',9,3,3),('Julian',8,13,7),('Ellen',9,13,7),('Sarah',7,8,5),
            ('Khalid',12,21,11),('Mikhail',28,28,21),('Katarina',9,3,3),
            ('Mikhail',28,28,21),('Katarina',9,3,3)])
        for variant in ('trial','closer'):
            proof=result[variant]
            self.assertEqual((proof['states'],proof['waits'],proof['video'],proof['party']),
                             (1621,1427,314,66))
            self.assertEqual(len(proof['poses']),14)
            self.assertEqual(len(proof['blank']),10)
            self.assertLessEqual(max(proof['blank']),253)
