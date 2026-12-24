"""Power-on controller path for mixed-case, narrow and wide renamed Katarina saves."""
from pathlib import Path
import sys


def run():
    import core_boot as core
    seq=[getattr(core,key.upper()) if key!="b" else 0 for key in sys.argv[3:]]
    original=core.button
    delay=max(600,(len(seq)-1)*30)
    def button(frame,route):
        if route!="save" or frame<570:
            return original(frame,route)
        if frame<600+delay:
            i=(frame-570)//30
            return seq[i] if i<len(seq) and frame%30<4 else None
        return original(frame-delay,route)
    shots={f+delay:s for f,s in core.SAVE_SHOTS.items()}
    core.SAVE_SHOTS={}
    core.button=button
    core.run(Path(sys.argv[1]),Path.cwd()/"test.sfc",Path("initial.srm").read_bytes(),
             "save",extra_save_shots=shots)


if __name__=="__main__":
    run()
