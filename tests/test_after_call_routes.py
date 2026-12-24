"""Regression checks for restoring a caller while retaining a callee's ID."""
import unittest

from tools import after_call_routes as routes, regression as r, sfc, windows


class PostCallRoutes(unittest.TestCase):
    def test_original_boundaries_and_returns(self):
        rom = r.rom_bytes()
        bounds = {k:(a,b) for k,_,a,b in sfc.event_ranges(rom)}
        for key,(_,_,resume,limit,_) in routes.RETURNS.items():
            a,b = bounds[int(key,16)]
            pc = resume-0xC00000
            ops = windows.decode(rom,a,b)
            self.assertEqual(b&65535,limit)
            self.assertEqual(ops[pc-2].code,windows.CALL)
            self.assertIn(pc,ops)
            for line,start,pause,close,page,x,y in routes.PAGES[key]:
                self.assertLess(start,pause)
                self.assertLess(pause+12,close)
                self.assertLess(x,256)
                self.assertLess(y,224)
                self.assertGreater(page,0)

    def test_return_must_restore_both_words_and_keep_retained_id(self):
        frame,retained,resume,limit,_ = routes.RETURNS["554"]
        pop = (frame,"pop",retained,0xFB7491,0x7491,1,resume,limit)
        step = (frame+1,"step",retained,resume,limit,0)
        def verify(rows):
            routes.check_return(rows,frame,retained,resume,limit)
        verify([pop,step])
        for bad in ([pop],[pop,pop,step],[step,pop],
                    [pop[:-2]+(resume+1,limit),step],
                    [pop[:-1]+(limit+1,),step],
                    [pop,step[:2]+(0x554,)+step[3:]],
                    [pop,step[:4]+(limit+1,0)],
                    [pop,step[:-1]+(1,)]):
            with self.subTest(rows=bad),self.assertRaises(ValueError):
                verify(bad)
