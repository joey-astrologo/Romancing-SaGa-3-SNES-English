"""Compare branching conversations, name substitutions and the original walk."""
from concurrent.futures import ThreadPoolExecutor
import json
import re
import struct
from . import cumin_sisters_run as run, cumin_thomas_cpu as cpu, latin, windows, event_rebuild
from .fennel_preview import STYLE,pic
from .remaster import check

s,v=run.s,run.v
r,previous=s.r,s.previous
ROOT=s.ROOT/'paired'
SHA='f5ed098e4d275f14fede59930eb6ecdc3e8b30acc2559372b6e37d82ea293fe7'
PATHS=('ordinary','tom','khalid')


def cases(base,trial):
    rows,n=cpu.cases(s.c.read(),base)
    def longer(row):
        return row[0]==0 and row[1]==0x491 and row[2]!=0xa7b0 and row not in rows[n:n+2]
    # Evaluate the sort key before sort temporarily empties the list.
    rows=[row for row in rows if not longer(row)]+[row for row in rows if longer(row)]
    hits=[]
    for i in range(3):
        limit=struct.unpack_from('<H',trial,0x6a36c0+2*(i==2))[0]
        pc,_,end,first,last=struct.unpack_from('<5H',trial,0x6a36d0+i*10)
        hits.append((0,0x491,limit,pc,end-0xd56d,first,last))
    prior=len(rows)
    rows.extend(hits)
    for hit in hits:
        for i in range(1,7):
            if i==5 and hit[4]==2:
                continue
            altered=list(hit)
            altered[i]+=1
            rows.append(tuple(altered))
    return rows,prior


def probes(root=ROOT):
    base=s.parent()
    trial=s.build(base)
    check(r.sha(trial)==SHA,'Unexpected image')
    rows,_=cases(base,trial)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(run.pub.p.probes,root,trial),
              pool.submit(v.e.f.capture,root/'palace',trial,candidate=SHA)]
        for side,cart in [('control',base),('trial',trial)]:
            jobs.append(pool.submit(cpu.cpu.capture,root/'sorted'/side,cart,rows))
        for job in jobs:
            job.result()
    v.capture(root,'trial',trial,'walk')
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(previous.run.capture,root/'thomas'/str(g)/name,trial,name,g)
              for g in previous.GAPS for name in previous.run.NAMES]
        for job in jobs:
            job.result()


def record(root=ROOT):
    run.replay(root,paths=PATHS)
    probes(root)


def dormant(stock):
    start,stop=s.NATIVE[0x48e]
    ops=windows.decode(stock,start,stop)
    seen=set()
    pending=[start]
    while pending:
        p=pending.pop()
        if p not in seen:
            seen.add(p)
            pending.extend(ops[p].successors())
    check(max(seen)==0x3b32ee and ops[max(seen)].code==0x2e and
          [ops[p].args[0]for p in sorted(seen)if ops[p].code==windows.DEST]==[0x490,0x492],
          'Changed invitation reachability')
    records=event_rebuild.extract(stock,extended=True)
    refs=[x['id']for x in records for code,args,_ in x.get('ops',[])if code==windows.DEST and args==[0x48f]]
    check(refs==['48E']and [p for p,o in ops.items()if o.code==windows.DEST and o.args==(0x48f,)]==[0x3b3328]
          and not any(max(seen)<x['start']<stop for x in records),'Another entry to the invitation')


def returns(root,base,trial):
    rows,n=cases(base,trial)
    def load(side,cart):
        d=root/'sorted'/side
        data=[line.split()for line in (d/'cpu.tsv').read_text().splitlines()]
        check((d/'sha256.txt').read_text()==r.sha(cart) and (d/'cases.tsv').read_text()==cpu.cpu.text(rows)
              and len(data)==len(rows)and all(len(x)==8 and x[0]==str(i+1)and x[6]=='8191'for i,x in enumerate(data)),
              'Wrong probe or stack')
        return data
    old,new=load('control',base),load('trial',trial)
    for i,(a,b)in enumerate(zip(old,new)):
        if n<=i<n+3:
            check(a[1]=='54212A' and b[1]=='FA5CAC','Live substitution missed')
        elif i<6182:
            check(a==b,'Changed prior hit or timing '+str(i))
        else:
            check(a[1]=='54212A' and a[:2]+a[3:]==b[:2]+b[3:],'Bad name accepted '+str(i))
    return dict(prior=n,identical=sum(a==b for a,b in zip(old[:n],new[:n])),hits=3,rejected=len(rows)-n-3)


def approach(root,info):
    paths=[('palace','palace'),('trial/walk','trial/walk')]
    paths.extend((f'trial/{g}/{name}',f'thomas/{g}/{name}')for g in previous.GAPS for name in previous.run.NAMES)
    for left,right in paths:
        old,new=previous.ROOT/left,root/right
        check((old/'sha256.txt').read_text().strip()==previous.SHA and (new/'sha256.txt').read_text().strip()==SHA,
              'Wrong approach')
        for p in old.iterdir():
            if p.suffix in ('.tsv','.bin','.z','.png','.json'):
                check(p.read_bytes()==(new/p.name).read_bytes(),'Changed older route '+right+'/'+p.name)
    for folder,digest in ((previous.ROOT,previous.SHA),(root,SHA)):
        for part in ('selector','markers53'):
            check((folder/part/'sha256.txt').read_text().strip()==digest,'Wrong dispatch recording')
    lines=(previous.ROOT/'selector/lookups.tsv').read_text().splitlines()
    for k,(lo,hi)in info['events'].items():
        start,end=s.NATIVE[k]
        check(lines[k]==f'{k:03X}\tFB\t{start&65535:04X}\t{end&65535:04X}\t1','Different native script')
        lines[k]=f'{k:03X}\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(lines)==3072 and lines==(root/'selector/lookups.tsv').read_text().splitlines(),'Other selector change')
    mask=bytearray((previous.ROOT/'markers53/routes.bin').read_bytes())
    for addr in info['marks']:
        i=addr-0x530000+1
        check(mask[i]==48,'Earlier letter overwritten')
        mask[i]=49
    check(len(mask)==229379 and len(info['marks'])==169 and mask==(root/'markers53/routes.bin').read_bytes(),
          'Changed script reader')


def ink(folder,control,hero,name,path,*,pages=None):
    who=hero if name in ('stock','typed')else name
    sarah=hero=='Sarah'
    count=0
    for i in range(6 if sarah else 7):
        im=v.pixels(folder/(pages[i] if pages is not None else f'page{i}.png'))
        def box(x,y,width,lines):
            nonlocal count
            got={(u,z)for u in range(width)for z in range(48)if im.getpixel((x+u,y+z))==(255,255,255)}
            want={(u,z+16*j)for j,line in enumerate(lines)for u,z in latin.compose(line.replace(hero,who),s.a.batch.FONT)[0]}
            check(got==want,f'Different lettering {folder} page {i} {lines} {len(got^want)}')
            count+=1
        if i==0:
            box(32,39,144,s.t.q.PAGES[50639][0])
        elif i<=2:
            box(32,39,144,s.PAGES[50398 if sarah else 50489][0])
        elif sarah:
            box(16,23,224,s.PAGES[50412][i-3])
        elif i==3:
            box(32,39,144,s.PAGES[50498][0])
        if i==2 or (not sarah and i==3):
            if path!='ordinary':
                area=(64,135,208,183)
                before=v.pixels(control/(pages[i] if pages is not None else f'page{i}.png'))
                check(im.crop(area).tobytes()==before.crop(area).tobytes(),'Shared reply changed')
            elif sarah:
                box(88,143,88,s.PAGES[50452][0])
            else:
                box(64,135,144,s.PAGES[50528][0])
        if not sarah and i>=4:
            box(64,135,144,s.PAGES[50510][i-4])
    return count


def pause_addresses(hero,path,trial,info):
    p=info['pauses']
    if hero=='Sarah':
        pcs=p[50398]+p[50452]+p[50412]if trial else[0xfb31a6,0xfb3227,0xfb31db,0xfb31fb]
    else:
        pcs=(p[50489]+p[50528]+p[50498]+p[50510]+[info['events'][0x48d][1]]if trial else
             [0xfb327a,0xfb32ed,0xfb328a,0xfb32ac,0xfb32c7,0xfb32d2])
    pcs[1]=dict(ordinary=pcs[1],tom=0xfb338d,khalid=0xfb33bb)[path]
    return [0x53a70f,*pcs]


def visit(folder,hero,path,gap,name,trial,info):
    steps=run.times(hero,gap,trial)
    frames=run.shots(hero,gap,trial)
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==(SHA if trial else previous.SHA) and meta['core']=='Snes9x'
          and meta['frames']==max(frames)-v.TURN and meta['captures']=={str(n-v.TURN):k for n,k in frames.items()}
          and {p.stem for p in folder.glob('*.png')}==set(frames.values()),'Missing picture or wrong ROM')
    lines=[row.split()for row in (folder/'field.tsv').read_text().splitlines()]
    rows={int(a[0]):a for a in lines}
    sarah=hero=='Sarah'
    start=79466 if sarah else 79469
    check(len(rows)==len(lines) and list(rows)==list(range(v.TURN,max(frames)))and all(len(a)==15 for a in lines)
          and rows[start][1]==('48A'if sarah else'48D') and rows[start+1][1]=='491','Different conversation')
    check([n for n,a in rows.items()if a[14]!='None']==[i for n in [79465,*steps]for i in range(n-1,n+2)]
          and all(a[14]in ('8','None')for a in lines),'Different buttons')
    pcs=pause_addresses(hero,path,trial,info)
    check(len(pcs)==len(steps)and all(int(rows[n][5],16)==pc and rows[n-45][5]==rows[n][5]and
          ((not sarah and n==steps[-1])or rows[n+1][5]!=rows[n][5])for n,pc in zip(steps,pcs)),
          'Lost advance '+str(folder))
    end=steps[-1]+(76 if sarah else 5)
    check(all(a[7]==str(int(79466<=n<end))for n,a in rows.items()),'Changed departure')
    saved=[]
    for tick in (79463,79474,steps[-1]-10,max(frames)):
        data=(folder/f'w{tick}.bin').read_bytes()
        check(len(data)==1280 and r.sha(data)==rows[tick-1][11],'Wrong party snapshot')
        if tick>=79474:
            check(data[0]==run.ACTORS[hero] and data[0x300:0x308]==run.encoded(hero,name),'Lost name')
        saved.append(data)
    flags=s.h(dict(ordinary='1a01c0',tom='1a0ac0',khalid='1a01a0')[path])
    check(saved[1][0x482:0x485]==flags and saved[3][0x482:0x485]==b'\x2a'+flags[1:]
          and saved[1][0x4aa]==0x70 and saved[3][0x4aa]==0x74,'Changed departure flags')
    if trial:
        live=[n for n,a in rows.items()if steps[0]<n<steps[1]and a[5]=='7ED56D']
        calls=list(info['calls'].items())
        calls=calls[:2]if sarah else calls[2:]
        if name!='stock':
            calls=calls[1:]
        check(len(live)==len(calls),'Unexpected name read')
        for tick,(pc,raw)in zip(live,calls):
            check(rows[tick][9].startswith(raw.hex())and int(rows[tick-1][5],16)+2==pc and
                  int(rows[tick+len(raw)+1][5],16)==pc,'Wrong name token')
    return lines,saved,end


def verify(root=ROOT):
    base=s.parent()
    trial=s.build(base)
    check(r.sha(trial)==SHA and trial==(root/'test.sfc').read_bytes(),'Wrong pub trial')
    info=s.event(base)
    dormant(r.rom_bytes())
    approach(root,info)
    stats=returns(root,base,trial)
    files=sorted(root.glob('*/*/*/*/*/field.tsv'))
    check(len(files)==192 and r.sha(b''.join(d.read_bytes()for d in files))==
          '5e45d4595bfd751216183853892ae24f45b1983d57e3e298336859e8f8d9bed7','Changed capture')
    records=[]
    for hero in run.ACTORS:
        for path in PATHS:
            for gap in run.GAPS:
                for name in run.NAMES:
                    a,b=[root/key/hero/path/str(gap)/name for key in ('control','trial')]
                    old,prev,end=visit(a,hero,path,gap,name,False,info)
                    new,after,finish=visit(b,hero,path,gap,name,True,info)
                    check(prev==after and end==finish and len(old)==len(new) and
                          all(x[:5]+x[7:8]+x[10:12]+x[13:14]==y[:5]+y[7:8]+y[10:12]+y[13:14]
                              for x,y in zip(old,new)),'Party, state, random cursor or movement changed')
                    check((a/'end.png').read_bytes()==(b/'end.png').read_bytes(),'Changed closing picture')
                    records.append(dict(hero=hero,path=path,gap=gap,name=name,frames=len(new),end=end,
                                        windows=ink(b,a,hero,name,path),pictures=len(list(a.glob('*.png')))+len(list(b.glob('*.png')))))
    return dict(sha256=SHA,parent=previous.SHA,cpu=stats,cases=records,
                windows=sum(x['windows']for x in records),pictures=sum(x['pictures']for x in records))


def gallery(stats,root=ROOT):
    check(stats['sha256']==SHA and stats['parent']==previous.SHA and stats['windows']==672 and
          stats['pictures']==1392 and len(stats['cases'])==96,'Wrong comparison')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Sarah and Ellen</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / LOANNE / PRIVATE EMULATOR STUDY</small>
<h1>Sarah and Ellen at the pub</h1>
<p>After joining the Princess Guard, Julian asks each sister where she will go. These seven Steam records follow the <a href="../../cumin-thomas/paired/index.html">Thomas trial</a>.</p>
<aside>The test uses a controller recording up to the table. It then supplies each sister’s name, player slot and conversation flags in memory. Full visits from their own openings remain to be checked.</aside>
<nav><a href="#Sarah">Sarah</a><a href="#Ellen">Ellen</a><a href="#names">Edited names</a><a href="#routes">Travel plans</a><a href="results.json">Test data</a></nav>''']
    def figure(actor,side,number,caption,name='stock',route='ordinary'):
        return pic(root,root/side/actor/route/'150'/name/f'page{number}.png',caption)
    for actor,titles,detail in [
        ('Sarah',['Back to Sinon','A quiet answer','A pause','What they’ve seen','Farewell'],
         'The original Japanese combines the start of Julian’s answer with his next thought. Steam gives “I get it.” its own pause. The repeated picture on the left shows where that one page splits.'),
        ('Ellen',['Julian’s question','Plans','Good wishes','Ellen’s reaction','A canned reply','A few days ago'],
         'Julian leaves before Ellen responds to his farewell. The original script returns before a separate invitation. That choice remains inactive.')]:
        page.append(f'<h2 id="{actor}">{actor}</h2><p>{detail}</p>')
        for i,title in enumerate(titles,1):
            old=i-int(actor=='Sarah'and i>3)
            page.append('<section>'+figure(actor,'control',old,'Before · '+title)+figure(actor,'trial',i,'English · '+title)+'</section>')
    page.append('''<h2 id="names">Edited names</h2><p>Both default spellings match their typed versions pixel for pixel. The shortest and widest test names keep the punctuation attached.</p>''')
    for actor,i in [('Sarah',5),('Ellen',1)]:
        for names in [('stock','typed'),('I','WWWWWWWW')]:
            page.append('<section>'+''.join(figure(actor,'trial',i,'Default · '+actor if name=='stock'else
                        'Keyboard · '+(actor if name=='typed'else name),name)for name in names)+'</section>')
    page.append('''<h2 id="routes">Two shared travel replies</h2><p>When a companion has already been chosen, another script supplies the lower box. These Japanese replies remain unchanged here. The test checks that the original flags still select them.</p>''')
    for actor in run.ACTORS:
        page.append('<section>'+''.join(figure(actor,'trial',2,actor+' · with '+k.title(),route=k)for k in PATHS[1:])+'</section>')
    page.append(f'''<h2>After the conversation</h2>
<p>All 96 pairs match on party data, quest flags, random cursor, return to control and final image. The tests cover eight names, two input schedules and three routes per sister. They check 672 English windows and 96 unchanged travel windows.</p>
<nav><a href="../../cumin/progress.html">Project progress</a><a href="../../../docs/cumin-sisters.md">Test notes</a></nav>
<p>Trial SHA-256 <code>{SHA}</code></p></main></html>''')
    text='\n'.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',text):
        check((f'id="{url[1:]}"' in text if url.startswith('#') else (root/url).is_file()),'Missing link '+url)
    return text


if __name__=='__main__':
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
    print(data['cpu'])
