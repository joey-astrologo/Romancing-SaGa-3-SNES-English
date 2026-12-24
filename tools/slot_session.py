"""Snes9x controller sequence for the overwrite choices and all three files."""
from pathlib import Path
import sys
from unittest.mock import patch

from . import core_boot as core

EXTRA = {10060:"confirm",10150:"no",10285:"canceled",10385:"again",10500:"overwritten",
         10790:"second",10890:"saved2",11165:"third",11260:"saved3",11490:"all"}
KEYS = {9840:core.A,9900:core.A,9980:core.A,10100:core.RIGHT,10220:core.A,10320:core.A,
        10410:core.A,10550:core.A,10650:core.A,10750:core.DOWN,10820:core.A,10930:core.A,
        11020:core.A,11120:core.DOWN,11190:core.A,11300:core.A,11400:core.A}


def controller(t,route,standard=core.button):
    if t<9840:
        return standard(t,route)
    return KEYS.get(t-t%10) if t%10<4 else None


if __name__=="__main__":
    from .name_entry_save import named_controller
    keys = named_controller(core,controller,english="--english" in sys.argv) if "--custom" in sys.argv else controller
    with patch.object(core,"button",keys):
        core.run(Path(sys.argv[1]),Path.cwd()/"test.sfc",b"\xff"*8192,"save",extra_save_shots=EXTRA)
