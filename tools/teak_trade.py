"""Private acquisition menu study from the existing Pidona business fixture."""
import os
import subprocess
import tempfile
from pathlib import Path
from . import cumin, moss as parent
from .remaster import check
r=parent.r
ROOT=r.WORK/'teak-trade'


def capture(folder,image,*,script='business.lua',extra=None):
    folder.mkdir(parents=True)
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,'Power fixture changed')
    (folder/'initial.srm').write_bytes(r.fills()['FF'])
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        cart=Path(tmp)/'test.sfc'
        cart.write_bytes(image)
        env=dict(os.environ,HOME=tmp,RS_OUT=str(folder.resolve()),RS_BUSINESS=str(r.TEST/script),
                 RS_VERSION='japanese',RS_POWER=str(r.POWER),**(extra or {}))
        with (folder/'run.log').open('w')as out:
            subprocess.run([r.MESEN,'--testrunner','--timeout=150',cart,r.TEST/'opening.lua'],
                           stdout=out,stderr=subprocess.STDOUT,env=env,cwd=tmp,timeout=180,check=True)
    (folder/'sha256.txt').write_text(r.sha(image))


if __name__=='__main__':
    capture(ROOT/'moss',parent.read())
