"""Assisted one-command timing and mask checks."""
from . import oleander as o, jasmine_draw as j
from .remaster import check
from concurrent.futures import ThreadPoolExecutor


def cases():
    return {key:(src,actor,origin,width,length,0xb3c,0xfd)
            for key,(src,actor,origin,width,title,slot,length,n,ptr)in o.ROWS.items()}


def others():
    result=dict(j.cases(),**j.controls())
    result.update(punch=(0x2804,0x153d,0x404,3,10,0xb3c,0xfd),
                  common=(0x2b62,0x154c,0xa04,9,10,0x848,0xfd),
                  narrow=(0x308,0x154c,0x404,7,8,0x848,0xfd),
                  highbyte=(0x2b62,0x155b,0x604,9,10,0x1b3c,0xfd),
                  othermap=(0x2b62,0x155b,0x604,9,10,0x1b4a,0xfd),
                  stone=(0x2a8,0x154c,0x404,5,8,0x848,0xfd),
                  crystal=(0x2b8,0x154c,0x404,7,8,0x848,0xfd))
    for field,col,val in [('owner',1,0x153d),('origin',2,0x604),('bank',6,0x7f),('width',3,6),
                          ('size',4,10),('event',5,0xb3d),('alias',0,0x500)]:
        row=list(cases()['fleuret'])
        row[col]=val
        result[field]=tuple(row)
    return result


def capture(root,cart,opts=None,workers=2,restore=False):
    if opts is None:
        opts=cases()
    root.mkdir(parents=True)
    (root/'start.mss').write_bytes((j.k.center.CONTROL/'start.mss').read_bytes())
    (root/'cases.tsv').write_text(''.join(name+''.join(f' {v:X}'for v in row)+'\n'for name,row in opts.items()))
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(j.k.spell_menu.capture,root/name,cart,script='narcissus.lua'if restore else'peony.lua',last=10750 if restore else 10600)for name in opts]
        for job in jobs:
            job.result()


def fixtures(restore):
    rows=cases()
    if restore:
        from .narcissus_draw import CASES
        rows.update(j.cases())
        rows.update({k:v for k,v in CASES.items()if k not in others()})
        rows.update({k:v for k,v in others().items()if k in ('owner','bank','alias','origin','width','size','event','highbyte')})
    else:
        # The two Feint fixtures use the same source. Keep the earlier
        # palace actor here and record Robin separately in shared_source.
        rows.update(others())
    return rows


def record(root,base,trial,workers=2):
    for restore in (False,True):
        for tag,b in [('control',base),('trial',trial)]:
            capture(root/('return'if restore else'initial')/tag,b,fixtures(restore),workers,restore)
    shared_source(root,base,trial)


def shared_source(root,base,trial):
    # The initial legacy set deliberately uses the same Feint pointer
    # on a different actor. Keep that negative comparison separate.
    for tag,img in [('control',base),('trial',trial)]:
        capture(root/'shared'/tag,img,{'feint':cases()['feint']},workers=1)


def verify(root,base,trial):
    result={}
    digests=o.r.sha(base),o.r.sha(trial)
    for mode,opts in [('initial',fixtures(False)),('shared',{'feint':cases()['feint']}),('return',fixtures(True))]:
        paths=[root/mode/t for t in ('control','trial')]
        restore=mode=='return'
        for p in paths:
            check((p/'start.mss').read_bytes()==(j.k.center.CONTROL/'start.mss').read_bytes() and
                  (p/'cases.tsv').read_text()==''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in opts.items()),
                  'Changed Mesen fixture')
        for key,row in opts.items():
            src,actor,origin,width,length,event,bank=row
            name=mode+'-'+key
            dirs=[path/key for path in paths]
            for folder,identity in zip(dirs,digests):
                check((folder/'sha256.txt').read_text().strip()==identity,'Unlinked draw')
            logs=[[(x.split())for x in (p/'draw.tsv').read_text().splitlines()
                   if x.split()[1].startswith('5E696'if restore else'C238')]for p in dirs]
            x,y=logs
            check(len(x)==len(y)==(2 if restore or bank==0x7f else 3) and x[0]==y[0] and
                  x[0][1:8]==['5E6963'if restore else'C2380F',f'{bank:02X}{src:04X}',f'{origin:04X}',
                  f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],'Wrong call '+name)
            active=cases().get(key)==row
            clocks=[]
            for a,b in zip(x[1:],y[1:]):
                check(a[:8]+a[9:12]+a[14:]==b[:8]+b[9:12]+b[14:],'Changed return '+name)
                if active and not restore:
                    check(b[8]==('0404'if a[1]=='C23813'else'0400'),'Wrong scratch '+name)
                else:
                    check(a[8]==b[8],'Wrong accumulator '+name)
                clocks.append([int(b[k])-int(a[k])for k in (12,13)])
            result[name]=clocks
            check((dirs[0]/'before.bin').read_bytes()==(dirs[1]/'before.bin').read_bytes(),'Different staging input')
            expect=bytearray((dirs[0]/'after.bin').read_bytes())
            if active:
                _,_,_,_,title,_,_,m,_=o.ROWS[key]
                mask=o.q.j.p.f.mask(title,width,m)
                for i in range(2):
                    at=48+2*(origin-0x404)+512*i
                    expect[at:at+m]=mask[i*m:i*m+m]
            check(len(expect)==5120 and expect==(dirs[1]/'after.bin').read_bytes(),'Staging mismatch '+name)
    changed={name:values for name,values in result.items()if any(v!=[0,0]for v in values)}
    check(changed==CLOCKS,'Unexpected return timing')
    return result


CLOCKS={
    'initial-fleuret':[[-2,0],[6,0]],'initial-rapier':[[-18,0],[-10,0]],'shared-feint':[[-4,0],[8,0]],
    'initial-matador':[[-4,0],[8,0]],'initial-piercing':[[-36,0],[-50,0]],
    'initial-highbyte':[[124,1],[132,0]],'initial-othermap':[[100,1],[108,0]],
    'initial-owner':[[870,1],[830,1]],'initial-origin':[[1106,1],[1108,0]],
    'initial-width':[[870,1],[830,1]],'initial-alias':[[566,1],[566,1]],
    'return-fleuret':[[-60,0]],'return-rapier':[[20,0]],'return-feint':[[8,0]],
    'return-matador':[[18,0]],'return-piercing':[[36,0]],'return-highbyte':[[182,0]],
    'return-owner':[[892,0]],'return-origin':[[972,0]],'return-bank':[[628,0]],
    'return-width':[[892,0]],'return-size':[[1012,0]],'return-event':[[186,0]],'return-alias':[[624,0]],
}
