"""Compare each changed work RAM digest during the Pidona jewel purchase."""
import ctypes
import sys
from unittest.mock import patch
from . import pidona_clue as clue, saffron_trial as q
from .remaster import check

r=q.r


def worker(digest,mode,*args):
    core=clue.a.CORE
    lib=clue.a.library()
    run=core.run
    def record(*par,**kw):
        step=core.button
        def read(frame,hero):
            button=step(frame,hero)
            tick=frame-1+(0 if mode=='cold' else clue.ENTRY)
            if tick>=32673:
                data=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                if tick in (33938,33947,33058,33657,33684,33928,33641,33968):
                    with open(f'd{tick}.bin','wb') as out:
                        out.write(data)
                log.write(f'{tick} {r.sha(data)} {r.sha(data[:0x1f00]+data[0x2000:])} {data[0x1f00:0x2000].hex()}\n')
            return button
        with patch.object(core,'button',read):
            run(*par,**kw)
    with open('page.tsv','w') as log,patch.object(core,'run',record):
        clue.worker(digest,mode,*args)


def record(layout='A'):
    from concurrent.futures import ThreadPoolExecutor
    root=q.TIMED/layout
    def pair(key,image):
        for mode in clue.MODES:
            checkpoint=[] if mode=='cold' else [str(root/'samples'/key/'cold/entry.bin')]
            clue.g.h._capture(root/'samples'/key/mode,image,r.sha(image),mode,*checkpoint,module='tools.saffron_jewel')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(pair,name,img)for name,img in [('base',q.a.read()),('test',q.read(root,layout))]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


SAMPLES={
    'cold':(1883,'4534e787d918893f3aeddd179bab875eaa2487c2bbd4b49e7ab48b1a98581b97',
            {33938:(0x95,0,1),33947:(0x278e,255,30)}),
    'clue':(1883,'4d54e39c3cb7083937688a59c3d798b9affb3b25186b7d2e98cb1aa6609a2251',
            {33641:(0xad,0,1),33968:(0x9f,28,26)}),
    'nosale':(407,'0d13531b00beadcdd38f21943ba9c30ebcc13d1a79c9ef574d1e79b3e4f7371f',
              {33657:(0xad,1,2),33684:(0x93,31,32),33928:(0x9b,5,6)}),
    'nohint':(390,'184a502538fccc91ba4b63367206b2af5d6f35fa33340c600b3cf6b0daac1c25',
              {33058:(0x9b,6,7)})}


def verify(path,mode):
    digest=q.DIGESTS['A']
    trial=q.read(path,'A')
    control=(path/'no_menu.sfc').read_bytes()
    check(q.equipment.apply(control)==trial,'Equipment isolation failed')
    orig,now=[p/'clue/edit'/mode for p in (q.a.ROOT,path)]
    isolated=path/'jewel/no_menu'/mode
    check((isolated/'sha256.txt').read_text()==r.sha(control) and
          (orig/'field.tsv').read_bytes()==(isolated/'field.tsv').read_bytes(),'Unexplained jewel changes')
    start=0 if mode=='cold' else clue.ENTRY
    traces=[]
    page=[]
    for d,cart,name in ((orig,q.a.SHA,'base'),(now,digest,'test')):
        rows=clue.read(d,cart,mode,True)[0]
        traces.append(rows)
        folder=path/'samples'/name/mode
        check((folder/'sha256.txt').read_text()==cart and
              (folder/'field.tsv').read_bytes()==(d/'field.tsv').read_bytes(),'Jewel observer changed the run')
        page.append((folder/'page.tsv').read_bytes())
    count,sha,other=SAMPLES[mode]
    check(r.sha(b''.join(page))==sha,'Changed jewel memory capture')
    check(all(x[:12]+x[13:]==y[:12]+y[13:] for x,y in zip(*traces)),'Changed jewel gameplay')
    changes=[int(x[0]) for x,y in zip(*traces) if x[12]!=y[12]]
    check(len(changes)==count and changes[0]==32673,'Unexpected jewel interval')
    data=[d.splitlines() for d in page]
    check(all(len(d)==2027 for d in data),'Missing jewel samples')
    for k,lines in enumerate(zip(*data),32673):
        rows=[row.split() for row in lines]
        for entry,trace in zip(rows,traces):
            check(int(entry[0])==k and entry[1].decode()==trace[k-start][12],'Wrong memory sample')
        before,after=[bytes.fromhex(v[-1].decode()) for v in rows]
        check(len(before)==len(after)==256 and before[:81]==after[:81] and before[123:]==after[123:],
              'Unreviewed value on page 1F')
        if k in other:
            raw=[(path/'samples'/key/mode/f'd{k}.bin').read_bytes() for key in ('base','test')]
            check(all(len(mem)==131072 and r.sha(mem)==row[1].decode() for mem,row in zip(raw,rows)),
                  'Unbound work RAM dump')
            check([(i,x,y) for i,(x,y) in enumerate(zip(*raw)) if x!=y and i>>8!=31]==[other[k]],
                  'Unreviewed change outside page 1F')
        else:
            check(rows[0][2]==rows[1][2],'Unreviewed jewel work RAM change')
    return count
