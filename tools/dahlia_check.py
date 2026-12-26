"""Cold boots, dialogue-independent battle streams and Mesen rejection fixtures."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import zip_longest
from tempfile import TemporaryDirectory
from pathlib import Path

from . import dahlia_fix as f, dahlia_run as run, dahlia_review as review, azalea_check as c
from .remaster import check

d,r,m=f.d,f.d.r,f.d.m
ROOT=f.ROOT
OLD=run.ROOT/'control'
# Complete recorded artifacts, including the compressed video and RAM.
# Labels 01 and end have independently checked torch phases in Mesen.
PINS={
    'route':('aff7a83f906960150bfae858df2df6cdedde9bdc19950fcaedfa2e4a2cc20c6e',
             '394ece284059823e23cade1800bd19802beee21a5b1e5bdb101a4cd9cf46ce6f'),
    'fight':('1a3e8dade10d2e51ca6e56b8a63f71ca0ba81ed3d86bfb32480139a55c2b7c69',
             '70665cda7f8cfcfdfe20888973754057d2716108e23e7eff3e7c9c7d062ec401'),
    'target':('3b5da30860fbcb36c55ef6545199436a217ea314309d53d23cb368426b6ed967',
             'c5d7640cc188f53080b9ed8337edfe13f2ab676cee958fd4bb99d63ad572782e'),
    'back':('fdb61adcbe38d11bfd9209deea2e8948a690e89fb1d2e65a69b6fd5f0962da5e',
             'babf949089cf52dd70c4e61d8d1e476e6386d91f0e0323c8956d6665863b658a'),
    'cancel':('5640f16280b081331bf5db7fe9ccb2cfaf79d3ae34398bb51b5980fcb7147b6b',
             '69e0872aed9f62e85d34bbb857b659dc98ca5de8b198d5fc60da5fa127589968'),
    'khalid':('56872f2a3cf495e0df446ac6cb2ea275fea85d861e6b809ba24cb402ae1affab',
             '5baa1cc1e4fcc2a932e38e35f7658fdf64250506d58bf96d02f3a3dbd91d2f21'),
    'thomas':('38bf9c531df1f586aa0d9e4733d3adf9f417347538ef252bf66a42311edb0342',
             '38bf9c531df1f586aa0d9e4733d3adf9f417347538ef252bf66a42311edb0342'),
    'upper/assist':('a060335d1feb4dc757495c892d850587244fb29c26081568891bafc1e8267068',
             '1167082ac83ae35da06b9081c98d2ea3716fa20d15b8c6d13d2ad05a9c541fce'),
    'lower/defend':('bdd7acac8d2eab08a70d4e1771c60564cf28ba18a6fe15594cde359d28cdcc96',
             '785dbc6f59b095b189055695a893464dcd93a6adc91a903f4e24c567a3f30b03'),
    'wrong/defend':('07e25e61478a51d8916047d7fbd49f5105c9d7f5f5292ca6661ab9447c1d8ffa',
             '3566d9fb83e3ffff7a32501dccbdec6b83d5b316fc6ca5d2ad4f7cb346055c22'),
    'native/defend':('eb5bac469e305ee3eaf298e79760481f860d81c8ece6c6c624c773c1d2d977db',
             'eb5bac469e305ee3eaf298e79760481f860d81c8ece6c6c624c773c1d2d977db'),
}
# Number of changed frames and distinct windows in the upper and lower slots.
COUNTS={'fight':(646,224,19,7),'khalid':(501,160,15,5),
        'target':(122,0,3,0),'back':(176,0,4,0),'cancel':(122,0,3,0)}
SHOTS={'fight':(22435,23100),'khalid':(65425,66079),'target':(22440,),
       'back':(22680,),'cancel':(22506,)}


def record(root,cart,workers=2):
    """Fresh boot for each route. The three short replays start in the new boot."""
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as stream:
        stream.write(cart)
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(m.q.q.f.capture,root/'khalid',cart),
              pool.submit(d.s.capture,root,cart,'thomas'),
              pool.submit(run.upper,root/'upper',cart)]
        jobs.extend(pool.submit(d.n.q._mesen,root/tag,cart,'nutmeg_ogre.lua')
                    for tag in ('lower','wrong','native'))
        run.victory(root,cart)
        jobs.extend(pool.submit(m.q.m.capture,root/tag,cart,tag,root/'route/s21790.bin')
                    for tag in ('target','back','cancel'))
        for job in jobs:
            job.result()


def digest(folder):
    h=sha256()
    for path in sorted(folder.iterdir()):
        if path.suffix not in ('.z','.tsv','.bin','.dp','.png')or path.name in ('01.png','end.png'):
            continue
        h.update(path.name.encode()+b'\0')
        sub=sha256()
        with path.open('rb')as src:
            for piece in iter(lambda:src.read(1024*1024),b''):
                sub.update(piece)
        h.update(sub.digest())
    return h.hexdigest()


def pair(root,key):
    return (m.ROOT if key=='khalid'else OLD)/key,root/key


def artifacts(root):
    for key,pins in PINS.items():
        for path,pin,rom in zip(pair(root,key),pins,(f.PARENT,f.SHA)):
            check((path/'sha256.txt').read_text().strip()==rom and digest(path)==pin,
                  'Changed evidence for '+str(path))
    # No changes whatsoever to Thomas, including the previously shifted Faye draw.
    check(PINS['thomas'][0]==PINS['thomas'][1],'Thomas changed')


def image(before,after,top):
    x,y=(30,7)if top else (36,151)
    check(before!=after and before[:512*(y-4)]==after[:512*(y-4)]and
          before[512*(y+20):]==after[512*(y+20):],'Different height')
    for j in range(y-4,y+20):
        k=512*j
        check(before[k:k+2*x]==after[k:k+2*x]and before[k+2*(x+66):k+512]==after[k+2*(x+66):k+512],
              'Change beyond right frame or before label')
    # Compare the contiguous white lettering and the shadow pixel by pixel.
    _,_,ink,edge=d.n.pixels(True)
    for color,want in ((c.INK,ink),(c.EDGE,edge)):
        observed=set()
        for j in range(16):
            k=(j+y)*512+2*x
            check(after[k-2:k]==after[k+120:k+122]==c.EDGE,'Broken side')
            observed.update((i+4,j)for i in range(60)if after[k+2*i:k+2*i+2]==color)
        check(observed==want,'Wrong Evil Ogre mask')


def pictures(root,key,dirs,export):
    ledger='frames.tsv'if key=='khalid'else 'boss.tsv'
    logs=[c.log(path,ledger)for path in dirs]
    steps=[int(x[0])for x in logs[0]]
    check(steps==list(range(steps[0],steps[-1]+1))and len(logs[1])==len(steps),'Incomplete frames')
    seen=[0,0,0,0]
    prev=None
    for i,((n,a),(t,b))in enumerate(zip_longest(*(c.STREAM(p/'screens.z',114688,steps)for p in dirs))):
        check(n==t,'Unpaired screen')
        for rows,raw in zip(logs,(a,b)):
            check(rows[i][:4]==[str(n),'256','224',r.sha(raw)],'Unlinked screen')
        if n in SHOTS[key]:
            for label,raw in (('before',a),('after',b)):
                dest=root/f'{key}-{n}-{label}.png'
                with TemporaryDirectory()as tmp:
                    path=Path(tmp)/'sample.png'
                    c.c.z.gate.a.CORE.png(path,raw,256,224,512,2)
                    if export:
                        dest.write_bytes(path.read_bytes())
                    check(path.read_bytes()==dest.read_bytes(),'Unlinked preview')
        if a==b:
            prev=None
            continue
        low=a[:32*512]==b[:32*512]
        image(a,b,not low)
        seen[low]+=1
        if prev!=low:
            seen[2+low]+=1
        prev=low
    check(tuple(seen)==COUNTS[key],'Changed panel exposure for '+key)
    return dict(frames=len(steps),upper=seen[0],lower=seen[1],targets=seen[2],attackers=seen[3])


def source(x,y,p,q):
    if (x,p)==(y,q):
        return
    check(x in ('fd0b79','fd0b7b')and y=='fd0b7b'and (p,q)in (('1307','1309'),('0105','0105')),
          'Unexpected source or grid movement')


def route(root,key,export):
    dirs=pair(root,key)
    old,new=[c.log(path,'field.tsv')for path in dirs]
    check(len(old)==len(new),'Short route')
    if key=='khalid':
        check(all(x[:12]+x[13:]==y[:12]+y[13:]for x,y in zip(old,new))and
              new[-1][1]=='B69'and len(new)==24851,'Changed Khalid campaign')
        turns=[c.log(path,'turns.tsv')for path in dirs]
        for x,y in zip_longest(*turns):
            check(x[:1]+x[2:3]+x[4:7]==y[:1]+y[2:3]+y[4:7],'Changed Khalid fighter or random cursor')
            source(x[1],y[1],x[3],y[3])
        for x,y in zip_longest(*(c.log(path,'boss.tsv')for path in dirs)):
            check(x[:3]+x[5:]==y[:3]+y[5:],'Changed boss status')
        steps=m.q.q.f.STEPS
    else:
        c.equal(old,new)
        for x,y in zip_longest(*(c.log(path,'boss.tsv')for path in dirs)):
            check(x[:3]+x[5:9]+x[11:]==y[:3]+y[5:9]+y[11:],'Changed actors or combat status')
            cursor={'24775':('fe9d9e','fe9da2'),'25815':('fe9dba','fe9dbe'),'27051':('fe9d8a','fe9d8e')}
            if x[0]in cursor:
                check((x[9],y[9])==cursor[x[0]]and x[:9]+x[10:]==y[:9]+y[10:],
                      'Unexpected native draw phase')
            else:
                source(x[9],y[9],x[10],y[10])
        if key=='fight':
            cold=[c.log(path,'field.tsv')for path in pair(root,'route')]
            c.equal(*cold)
            check(old==cold[0][21790:]and new==cold[1][21790:]and new[-1][1]=='B59',
                  'Detached fight or changed ending')
            steps=range(21790,30977)
    data=pictures(root,key,dirs,export)
    if key in ('fight','khalid'):
        changed=0
        for (n,x),(u,y)in zip_longest(*(c.STREAM(p/'memory.z',131072,steps)for p in dirs)):
            check(n==u and x[0xf000:0xf500]==y[0xf000:0xf500],'Changed party')
            if key=='fight':
                check(r.sha(x)==old[n-21790][13]and r.sha(y)==new[n-21790][13],'Disconnected memory')
            if x!=y:
                check(n>=(22023 if key=='fight'else 65407),'Early memory drift')
                changed+=1
        check(all(0x1f00<=j<0x2000 or j==0x9fa for j in c.c.z.changes(x,y)),'Unexpected final residue')
        data.update(memory=len(steps),changed=changed,end=new[-1][1])
    return data


def assisted(root):
    up=pair(root,'upper/assist')
    down=pair(root,'lower/defend')
    for key in ('upper/assist','lower/defend','wrong/defend','native/defend'):
        paths=pair(root,key)
        d.n.a.SAME([p.parent for p in paths],'start.mss')
        if paths[0].name=='defend':
            d.n.a.SAME(paths,'state.bin',2800*2308)
            for path in paths:
                check(r.sha((path/'01.png').read_bytes())in set(d.n.a.LIGHT.values())and
                      r.sha((path/'end.png').read_bytes())in set(d.n.q.scratch.bird.NATIVE_END.values()),
                      'Unrecognised lighting')
    for i in range(1,27):
        original=d.n.a.SAME(up,f'{i}in.bin',2048)
        if i!=4:
            d.n.a.SAME(up,f'{i}out.bin',2048)
            continue
        data=d.upper(True)
        expect=bytearray(original)
        for pos,size in ((0x230,144),(0x430,144),(0x80,64),(0x680,64)):
            expect[pos:pos+size]=data[:size]
            data=data[size:]
        check(not data and expect==(up[1]/'4out.bin').read_bytes(),'Wrong upper tile transfer')
    exits={}
    for x,y in zip_longest(*(c.log(p,'probe.tsv')for p in up)):
        if x[1]=='C244DF':
            check(x[:-1]==y[:-1],'Changed target return state')
            exits[int(x[0])]=int(y[-1])-int(x[-1])
    check(len(exits)==26 and {i:v for i,v in exits.items()if v}=={4:6,21:42,23:-146},
          'Unexpected target timing')
    d.n.a.SAME(down,'actors.tsv')
    d.n.a.SAME(down,'draw.tsv')
    initial=d.n.a.SAME(down,'1-C2C9E2.bin',0x3800)
    check((down[1]/'1-C2C9E6.bin').read_bytes()==d.n.transfer(initial,True),'Wrong lower tile transfer')
    panel=d.n.scene(down,'91.png',True)
    wrong=pair(root,'wrong/defend')
    d.n.a.SAME(wrong,'91.png')
    d.n.a.SAME(wrong,'1-C2C9E6.bin')
    for x,y in zip_longest(*(c.log(p,'actors.tsv')for p in wrong)):
        check(x[:-2]+x[-1:]==y[:-2]+y[-1:]and int(y[-2])-int(x[-2])==306*(x[0]=='1-C2C9E6'),
              'Changed wrong-actor return')
    return dict(upper=26,lower=3,master_clocks=dict(upper=6,lower=0,width=42,bank=-146,actor=306),**panel)


def verify(root=ROOT,*,export=False):
    check((root/'test.sfc').read_bytes()==f.apply(d.parent()),'Different trial')
    artifacts(root)
    result=dict(parent=f.PARENT,trial=f.SHA,mesen=assisted(root),thomas=129416)
    for key in COUNTS:
        result[key]=route(root,key,export)
    result['frames']=sum(result[k]['frames']for k in COUNTS)
    result['visible']=sum(result[k]['upper']+result[k]['lower']for k in COUNTS)
    return result


def gallery(root=ROOT):
    import json
    report=verify(root,export=True)
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dahlia · Evil Ogre</title><style>{review.STYLE}
.zoom{{aspect-ratio:104/32;overflow:hidden;margin:.6em 0;position:relative}}
.zoom img{{width:246.15385%;position:absolute;margin:0;left:-15.38462%}}
.low img{{top:-443.75%}}</style>
<main><small>ROMANCING SAGA 3 / DAHLIA / PRIVATE BATTLE REVIEW</small>
<h1>Evil Ogre</h1>
<p>Option B gives the name 60 pixels inside each frame. The 47-pixel lettering leaves six pixels on the left and seven on the right. The same Bold lettering appears when you choose the Ogre and when it attacks.</p>
<aside>Both opening routes start from power-on. Each comparison shows an enlarged detail and the full Snes9x frame. Select any picture to see the original capture.</aside>''']
    for key,title in zip(COUNTS,('Katarina','Khalid','Hold the target','Back out and return','Cancel and return')):
        for i,n in enumerate(SHOTS[key]):
            caption='The Ogre attacks'if i else 'Selecting a target'
            html.append(f'<h2>{title} · {caption} · {n:,}</h2><section>')
            for tag,name in [('before','Azalea · Original'),('after','Dahlia B · 6 / 7 px')]:
                path=root/f'{key}-{n}-{tag}.png'
                if tag=='after':
                    review.screen(path,True,i==0)
                card=review.pic(root,path,name)
                link=card[card.index('<a '):card.index('</figure>')]
                zoom='<div class="zoom'+(' low'if i else '')+'">'+link+'</div>'
                html.append(card.replace('</figcaption>','</figcaption>'+zoom))
            html.append('</section>')
        if key=='khalid':
            html.append('<h2>Three alternate inputs</h2><p>These Snes9x replays start from the same checkpoint on Katarina’s route. Only the controller inputs change.</p>')
    html.append(f'''<h2>What changed</h2><p>In {report["frames"]:,} paired frames, {report["visible"]:,} differed inside the two panels. All other pixels matched. The party, controller responses and random cursor matched through both victories. The upper draw returned six master clocks later in the assisted Mesen check, on the same scanline. The lower draw returned at the same clock.</p>
<p>A separate Thomas replay produced identical logs, images and memory samples. Hardware testing remains open.</p>
<nav><a href="results.json">Measurements</a><a href="../../../docs/dahlia.md">Verification notes</a></nav></main></html>''')
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(''.join(html))
    return report
