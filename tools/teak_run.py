"""Repeat the assisted Pidona acquisition and drive both cursor wraps."""
from concurrent.futures import ThreadPoolExecutor
from . import teak_labels as v,business
t,r,ROOT=v.t,v.r,v.t.ROOT


def script(folder,loop,patched):
    text=(r.TEST/'business.lua').read_text()
    if patched:
        # Report execution of the three replacement draws separately.
        hooks=''.join(f'hook({pc},function()entry("bold","{i}") end)\n'
                      for i,pc in enumerate(v.code_and_entries()[1],13))
        text=text.replace('local keys',hooks+'local keys')
    if loop:
        a,b=text.index('local keys'),text.index('emu.addEventCallback')
        text=text[:a]+'''local keys = {[1200]="left",[1260]="right",[1320]="right",[1380]="right",
            [1440]="a",[1620]="b",[1800]="left",[1860]="left"}
''' + text[b:]
        a,b=text.index('local shots'),text.index('local function long')
        text=text[:a]+'''local shots = {[1200]="board",[1260]="left",[1320]="right",[1380]="buy",
               [1440]="partners",[1620]="sub",[1800]="back",[1860]="again",[1920]="raised"}
''' + text[b:]
    out=folder/('loop'if loop else 'bid')/('trial.lua'if patched else 'base.lua')
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as file:
        file.write(text)
    return out


def run(folder,base,trial):
    def record(pair):
        loop,en=pair
        src=script(folder,loop,en)
        path=src.with_suffix('')
        cart=trial if en else base
        t.capture(path,cart,script='teak_trade.lua',extra={'RS_TRADE_SCRIPT':str(src.resolve())})
        if not loop:
            business.verify(list(normalize(r.read_trace(path))),cart,'japanese')
    with ThreadPoolExecutor(2)as jobs:
        list(jobs.map(record,[(loop,en)for loop in (False,True)for en in (False,True)]))


def normalize(rows):
    for tick,kind,value in rows:
        if kind=='bold':
            addr,size,*_=v.MENU[int(value)-13]
            kind,value='render',f'message {value} FD{addr:04X} {size}'
        yield tick,kind,value
