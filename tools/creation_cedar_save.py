"""Record a controller-created MM name through the menu, slot one and restart."""
from pathlib import Path
import sys


def controller(original):
    keys=(core.DOWN,0,0,0,0,core.RIGHT,core.RIGHT,core.DOWN,core.DOWN,core.A,core.A,core.START)
    def read(frame,route):
        if route=="save" and 561<=frame<690:
            if frame>=570 and frame%10<3:
                return keys[(frame-570)//10]
            return None
        return original(frame,route)
    return read


if __name__=="__main__":
    import core_boot as core
    core.button=controller(core.button)
    core.run(Path(sys.argv[1]),Path("test.sfc").resolve(),Path("initial.srm").read_bytes(),sys.argv[2])
