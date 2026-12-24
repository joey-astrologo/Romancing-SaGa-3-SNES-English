"""Independent libretro worker for a controller-entered name and a real slot-one save."""
from pathlib import Path
import sys

def named_controller(core,normal,*,english=False):
    def input_name(frame,route):
        if route=="save" and 561<=frame<690:
            count=8 if english else 4
            for index,key in enumerate((core.DOWN,*([0]*count),core.A,core.RIGHT,core.A,core.RIGHT,core.A,core.START)):
                start = 570+(7 if english else 10)*index
                if start<=frame<start+3:
                    return key
            return None
        return normal(frame,route)

    return input_name


if __name__=="__main__":
    import core_boot as core
    core.button = named_controller(core,core.button,english="--english" in sys.argv)
    core.run(Path(sys.argv[1]),Path.cwd()/"test.sfc",Path("initial.srm").read_bytes(),sys.argv[2])
