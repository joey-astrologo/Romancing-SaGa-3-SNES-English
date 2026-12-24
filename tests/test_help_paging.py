"""Visibility, cursor and temporary page checks for the private Mesen study."""
import json
import unittest

from tools import help_paging as paging


class HelpPaging(unittest.TestCase):
    def test_counter_only_advances_while_help_is_visible(self):
        for key in paging.CASES:
            for duration in (120,180,270):
                s=paging.expected(key,duration)
                start=paging.ENTRY[key]
                self.assertEqual(s[start][2:],(1,1))
                self.assertEqual(s[start+duration-1][2:],(1,duration))
                self.assertEqual(s[start+duration][2:],(2,1))
                self.assertEqual(s[start+2*duration][2:],(1,1))
                self.assertEqual(s[14762][2:],(1,91))
                resume=paging.RESUME[key]
                self.assertFalse(any(t in s for t in range(14763,resume)))
                self.assertEqual(s[resume][2:],(1,92))
                self.assertEqual(s[resume+duration-91][2:],(2,1))

    def test_moving_and_switching_characters(self):
        for key,(first,second,single) in paging.CASES.items():
            for duration in (120,180,270):
                s=paging.expected(key,duration)
                self.assertEqual(s[14312][1:],(second,1,1))
                self.assertEqual(s[14342][1:],(single,1,0))
                self.assertEqual(s[14640][1:],(single,1,0))
                self.assertEqual(s[14642][1:],(second,1,1))
                self.assertEqual(s[14672][1:],(first,1,1))
                self.assertEqual(s[15182][1:3],(first,1 if duration==120 else 2))
                self.assertEqual(s[paging.REOPEN[key]],(paging.ACTOR[key]-1,first,1,1))

    def test_selection_beats_same_frame_expiry(self):
        for key,(_,second,_) in paging.CASES.items():
            t=paging.ENTRY[key]+600
            seq=paging.expected(key,120,True)
            self.assertEqual(seq[t-1][2:],(1,120))
            self.assertNotIn(t,seq)
            self.assertEqual(seq[t+1][1:],(second,1,1))

    def test_assisted_trials(self):
        root=paging.OUT
        if not (root/"report.json").is_file():
            self.skipTest("Use tools.help_paging --capture to record private evidence")
        image=(paging.r.WORK/"rowan4/test.sfc").read_bytes()
        result=paging.verify(root,image)
        saved=json.loads((root/"report.json").read_text())
        self.assertEqual(saved["measurements"],result)
        self.assertEqual(sum(row["shots"] for row in result.values()),668)
        self.assertEqual(sum(row["frames"] for row in result.values()),16088)
        self.assertEqual(result["skills/120"]["flips"],[13833,13953,14073,14193,14972,15092])
        self.assertIn(14292,result["spells/120"]["flips"])
        self.assertNotIn(14292,result["race/spells/120"]["flips"])
        for case in paging.CASES:
            race=result[f"race/{case}/120"]
            self.assertEqual(race["expiry"],paging.ENTRY[case]+600)
            self.assertNotIn(race["expiry"],race["flips"])
        self.assertEqual(result["skills/180"]["flips"],[13893,14073,14253,15032])
        self.assertEqual(result["skills/270"]["flips"],[13983,14253,15122])
        self.assertEqual(result["spells/180"]["flips"],[13872,14052,14232,15041,15492])
        self.assertEqual(result["spells/270"]["flips"],[13962,14232,15131])
        for key in paging.CASES:
            frames=saved["views"][key]["frames"]
            self.assertEqual([row[0] for row in frames],paging.shots(key))
            for t,*_ in frames:
                for delay in paging.DURATIONS:
                    self.assertTrue((root/key/str(delay)/f"{t}.png").is_file())
