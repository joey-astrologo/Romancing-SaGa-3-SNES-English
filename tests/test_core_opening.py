"""Cross-core replay checks for event 846 and the start of event 848."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from tools import core_boot as worker, core_opening as opening, core_room, regression


class OpeningCores(unittest.TestCase):
    def test_input(self):
        for route,turns in (("julian",(1500,1740)), ("renamed",(1800,2010))):
            for first in turns:
                self.assertEqual([(t,worker.button(t,route)) for t in range(first,first+64)
                                  if worker.button(t,route)], [(first,8),(first+60,8)])
        self.assertEqual([worker.button(t,"julian") for t in (300,330,600,1290,1320,1710,1920)],
                         [None,8,3,None,8,None,8])
        self.assertEqual([worker.button(t,"renamed") for t in (300,330,570,600,630,660,930,960,990,1020)],
                         [5,8,7,5,8,7,8,3,3,8])

    def report(self, route):
        times = ((1288,1462,1537,1596,1666,1708,1767,1830,1890,2142) if route == "julian" else
                 (1619,1787,1836,1894,1965,2007,2042,2098,2127,2352))
        return dict(route=route, frames=times[-1], captures=dict(zip(map(str,times),opening.SHOTS)),
                    state=opening.expected_states(route))

    def test_capture_timing_and_pins(self):
        pins = json.loads((Path(__file__).parent/"mesen/core-opening.json").read_text())
        self.assertEqual(set(pins), set(opening.ROUTES))
        for route,refs in pins.items():
            self.assertEqual(tuple(refs), opening.SHOTS)
            self.assertEqual(len(set(refs.values())), 10)
            report = self.report(route)
            self.assertEqual(set(map(int,report["state"])), worker.opening_samples(route))
            opening.verify(report,"snes9x",route)
            opening.verify(dict(report,state={}),"bsnes",route)
            with self.assertRaisesRegex(ValueError,"trace"):
                opening.verify(report,"bsnes",route)
            report["captures"].pop(str(report["frames"]))
            with self.assertRaisesRegex(ValueError,"schedule"):
                opening.verify(report,"snes9x",route)
            with self.assertRaisesRegex(ValueError,"clouds"):
                regression.compare(dict(refs, clouds=refs["rain"]),refs)

    def test_name_script_and_return(self):
        a,b = (self.report(route)["state"] for route in ("julian","renamed"))
        self.assertEqual(a["1749"]["name"],"8CA8000000000000")
        self.assertEqual(a["1751"]["end"],"D56F")
        self.assertEqual(b["2019"]["name"],"8CA88283848586AD")
        self.assertEqual([b[str(t)]["pc"] for t in range(2019,2028)],
                         [f"7E{0xD56D+i:04X}" for i in range(9)])
        for state,t in ((a,"1752"),(b,"2028")):
            self.assertEqual((state[t]["pc"],state[t]["end"]),("FCE338","E3F1"))

    def test_changed_state(self):
        for t,key,value in (("1889","pc","FCE198"),("2019","name","8CA8000000000000"),
                            ("2020","hero",0),("2028","end","E3A6"),("2152","event","846"),
                            ("2352","pc","FC1838")):
            report = self.report("renamed")
            report["state"][t][key] = value
            with self.assertRaisesRegex(ValueError,t):
                opening.verify(report,"bsnes2014_accuracy","renamed")
        with self.assertRaisesRegex(ValueError,"trace"):
            opening.verify(dict(self.report("julian"),state={}),"snes9x","julian")

    def test_complete_matrix(self):
        cases = {}
        trial = dict(sha256="cart",pairs={})
        for route,(pauses,_,transfer) in opening.ROUTES.items():
            trial["pairs"][route] = dict(pauses=list(pauses),handoff=transfer)
            ref = "mesen-finale-"+route
            cases[ref] = dict(rom="cart",sram="ff",reference="mesen-upper-"+route,
                              comparisons=27 if route=="julian" else 15)
            for core in core_room.CORES:
                cases[core+"-finale-"+route] = dict(rom="cart",sram="ff",reference=ref,comparisons=10,
                    frames=transfer+200,state_checks=0 if core=="bsnes" else 17 if route=="julian" else 23)
        self.assertEqual(len(opening.verify_matrix(cases,trial,"ff")),6)
        for field,value in (("rom","other"),("sram","00"),("comparisons",9),("state_checks",0),
                            ("reference","mesen-finale-renamed")):
            bad = deepcopy(cases)
            bad["snes9x-finale-julian"][field] = value
            with self.assertRaisesRegex(ValueError,"snes9x"):
                opening.verify_matrix(bad,trial,"ff")
        del cases["bsnes-finale-renamed"]
        with self.assertRaisesRegex(ValueError,"bsnes-finale-renamed"):
            opening.verify_matrix(cases,trial,"ff")
