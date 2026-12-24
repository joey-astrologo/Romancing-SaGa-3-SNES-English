"""Independent libretro worker for a controller-entered name and a real slot-one save."""
from pathlib import Path
import sys

def named_controller(core,normal):
    def input_name(frame,route):
        if route=="save" and 561<=frame<690:
            for index,key in enumerate((core.DOWN,0,0,0,0,core.A,core.RIGHT,core.A,core.RIGHT,core.A,core.START)):
                start = 570+10*index
                if start<=frame<start+3:
                    return key
            return None
        return normal(frame,route)

    return input_name


if __name__=="__main__":
    import core_boot as core
    core.button = named_controller(core,core.button)
    core.run(Path(sys.argv[1]),Path.cwd()/"test.sfc",Path("initial.srm").read_bytes(),sys.argv[2])
