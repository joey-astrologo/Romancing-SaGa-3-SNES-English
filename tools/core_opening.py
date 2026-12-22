"""Match the complete English opening to Mesen on three libretro cores."""
from . import core_boot as worker, core_room
from .remaster import check

ROUTES = worker.OPENING
SHOTS = (*worker.PAGES, "clouds")
PAUSE_PC = ("E12A","E198","E1FA","E25B","E2D6","E32C","E354","E392","E3EA")


def expected_states(route):
    """Sample each pause, the temporary name script and the transition to 848."""
    pauses, lookup, transfer = ROUTES[route]
    custom = route == "renamed"
    name = "8CA88283848586AD" if custom else "8CA8"
    length = len(name)//2
    states = {}

    def at(frame, pc, end="E3F1"):
        states[str(frame)] = dict(event="848" if frame >= transfer else "846", pc=pc,
            end=end, active=1, hero=2 if custom else 0,
            name=name.ljust(16, "0") if frame >= lookup else "00"*8)

    for frame, pc in zip(pauses, PAUSE_PC):
        at(frame, "FC"+pc)
    at(lookup-1, "FCE336")
    for i in range(length+1):
        at(lookup+i, f"7E{0xD56D+i:04X}", f"{0xD56D+length:04X}")
    at(lookup+length+1, "FCE338")
    at(transfer-1, "FCE3EE")
    at(transfer, "FC1836", "1867")
    at(transfer+200, "FC183E", "1867")
    return states


def verify(report, core, route):
    check(core in core_room.CORES and route in ROUTES, "Unknown opening replay")
    shots = worker.opening_shots(route)
    check(report["route"] == route and report["frames"] == max(shots)
          and report["captures"] == {str(t): key for t,key in shots.items()},
          "Incorrect opening capture schedule")
    expected = {} if core == "bsnes" else expected_states(route)
    check(report["state"].keys() == expected.keys(), "Incomplete opening state trace")
    for frame, state in expected.items():
        check(report["state"][frame] == state, f"Wrong opening state on frame {frame}")


def verify_matrix(cases, trial, seed):
    matched = []
    for route,(pauses,lookup,transfer) in ROUTES.items():
        ref = "mesen-finale-"+route
        base = cases.get(ref, {})
        pair = trial["pairs"][route]
        check(pair["pauses"] == list(pauses) and pair["handoff"] == transfer
              and base.get("rom") == trial["sha256"] and base.get("sram") == seed
              and base.get("reference") == "mesen-upper-"+route
              and base.get("comparisons") == (27 if route == "julian" else 15),
              f"Missing or changed Mesen opening reference for {route}")
        for core in core_room.CORES:
            key = core+"-finale-"+route
            case = cases.get(key, {})
            check(case.get("reference") == ref and case.get("rom") == trial["sha256"]
                  and case.get("sram") == seed and case.get("comparisons") == len(SHOTS)
                  and case.get("frames") == transfer+200
                  and case.get("state_checks") == (0 if core == "bsnes" else len(expected_states(route))),
                  f"Incomplete opening replay for {key}")
            matched.append(key)
    return matched
