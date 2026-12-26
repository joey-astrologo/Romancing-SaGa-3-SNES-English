"""Paired battle evidence for the controller journey to Gon and synthetic guard calls."""
import json
from itertools import zip_longest
from . import daphne as x, dogrose_check as q, fennel_rows, oleander_draw as od
from .remaster import check

u,r,c=x.u,x.r,q.c
ACTIVE=x.TARGETS+x.HEADERS
NAME_PHASE=(-20,)*4+(-10,)*4+(22,)*3+(0,)*23+(528,0,154,428,320,296,0,0,164,62,128,0,192,406,0)
NAME_LINES=(44,46,47)
AIM=('aim','aimtwo','aimthree')
DELAY={
 'primary':{**dict.fromkeys(AIM,[(22,0),(32,0)]),'bank':[(184,1)],'cells':[(616,1),(622,0)],
            'event':[(714,0),(764,0)],'other':[(252,1),(270,0)],'row':[(276,1),(286,0)],'size':[(220,1),(266,0)]},
 'back':{**dict.fromkeys(AIM,[(38,0)]),'alias':[(96,0)],'bank':[(232,0)],'cells':[(700,1)],'event':[(842,1)],
         'other':[(480,1)],'row':[(362,0)],'size':[(280,0)]},
 'aliases':{'moss':[(106,0)],'tackle':[(140,0)],'thunder':[(18,0)]},'alt':{}
}


def expected(visible,row,compact=False):
    if row not in ACTIVE:
        return visible
    if row in x.HEADERS:
        mask=x.d.p.s.cedar.tiles('Charl',4)
        pieces=((0x8430,144),(0x8630,144))
    elif row[1]==0xe00:
        mask=x.d.p.s.cedar.tiles('Kamaitachi',5)
        pieces=((0x8430,176),(0x8630,176))
    else:
        mask=x.firespit(compact)
        pieces=((0x8430,128),(0x8630,128),(0x8280,48),(0x8880,48))
    out=bytearray(visible)
    start=0
    for addr,n in pieces:
        lo=addr-0x8200
        out[lo:lo+n]=mask[start:start+n]
        start+=n
    check(start==len(mask),'Partial graphic')
    return out


def paired(root,key):
    return [root/side/key for side in u.SIDES]


def linked(folder,digest):
    check((folder/'sha256.txt').read_text().strip()==digest,'Unrelated '+str(folder))


def requests(paths,text):
    for path in paths:
        check((path/'start.mss').read_bytes()==(od.j.k.center.CONTROL/'start.mss').read_bytes()
              and (path/'cases.tsv').read_text()==text,'Changed request list or fixture')


def names(root,images,aligned=False,compact=False):
    result={}
    clocks=NAME_PHASE[:8]+(238,)*3+NAME_PHASE[11:] if aligned else NAME_PHASE
    for group,rows,delta in [('names',u.name_cases(),clocks),('recruit',u.RECRUIT,(40,46))]:
        folders=paired(root,group)
        requests(folders,''.join(' '.join(f'{v:X}'for v in row)+'\n'for row in rows))
        paths=[folder/'draw'for folder in folders]
        for p,img in zip(paths,images):
            linked(p,img)
        logs=[c.c.log(p,'draw.tsv')for p in paths]
        check(all(len(log)==2*len(rows)==2*len(delta)for log in logs),'Missing guard requests')
        for i,row in enumerate(rows):
            kind,ptr,bank,actor,origin,width,event,length=row
            call,end=('C237CB','C237CF')if kind==1 else('C244DB','C244DF')
            (a,m),(b,n)=[log[i*2:i*2+2]for log in logs]
            tag=f'{group} {i+1}'
            check(a==b and a[:2]==[str(i+1),call]and a[3:9]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}',
                  f'{width:04X}',f'{actor:04X}',f'{length:02X}']and a[17]==f'{event:04X}','Call '+tag)
            check(m[:2]==[str(i+1),end]and len(m)==len(n)==19 and m[:14]+m[16:]==n[:14]+n[16:]and
                  int(n[14])-int(m[14])==delta[i]and int(n[15])-int(m[15])==int(i in NAME_LINES or aligned and 8<=i<=10),'Return '+tag)
            for pc in (call,end):
                old,new=[(p/f'{i+1}-{pc}.bin').read_bytes()for p in paths]
                check(len(old)==14336 and (expected(old,row,compact)if pc==end else old)==new,'Screen '+tag+' '+pc)
        result[group]=dict(cases=len(rows),matches=sum(row in ACTIVE for row in rows),clock_offsets=delta)
    return result


def commands(root,images,aligned=False):
    result={}
    for group in DELAY:
        restore=group in ('back','aliases')
        rows=u.ALIAS if group in ('aliases','alt')else u.commands(restore)
        paths=paired(root,group)
        requests(paths,''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in rows.items()))
        changes={}
        for key,row in rows.items():
            src,actor,origin,width,length,event,bank=row
            tag=group+' '+key
            dirs=[p/key for p in paths]
            for p,img in zip(dirs,images):
                linked(p,img)
            a,b=[[frame for frame in c.c.log(p,'draw.tsv')if frame[1].startswith('5E696'if restore else'C238')]for p in dirs]
            check(len(a)==len(b)==(2 if restore or bank==0x7f else 3)and a[0]==b[0] and
                  a[0][1:8]==['5E6963'if restore else'C2380F',f'{bank:02X}{src:04X}',f'{origin:04X}',
                  f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],'Call '+tag)
            shifts=[]
            for before,after in zip(a[1:],b[1:]):
                check(before[:12]+before[14:]==after[:12]+after[14:],'CPU return '+tag)
                shifts.append(tuple(int(after[k])-int(before[k])for k in (12,13)))
            if any(off!=(0,0)for off in shifts):
                changes[key]=shifts
            check((dirs[0]/'before.bin').read_bytes()==(dirs[1]/'before.bin').read_bytes(),'Staging input '+tag)
            exp=bytearray((dirs[0]/'after.bin').read_bytes())
            if key in AIM:
                mask=fennel_rows.mask('Aim',6,160)
                for i in (0,1):
                    at=0x430+512*i
                    exp[at:at+160]=mask[160*i:160*(i+1)]
            check(len(exp)==5120 and exp==(dirs[1]/'after.bin').read_bytes(),'Command buffer '+tag)
        delays=DELAY[group]
        if aligned and group=='primary':
            delays={**delays,**dict.fromkeys(AIM,[(-138,0),(-122,-1)])}
        check(changes==delays,'Changed command timing '+group)
        result[group]=dict(cases=len(rows),matches=len(set(rows)&set(AIM)),clock_offsets=changes)
    return result


def digests(root):
    def paths(side):
        p=root/side
        yield from (p/key for key in ('cold','battles','undo'))
        yield from (p/key/'draw'for key in ('names','recruit'))
        for key in DELAY:
            yield from sorted(folder for folder in (p/key).iterdir()if folder.is_dir())
    return tuple(r.sha(''.join(c.d.digest(p)for p in paths(side)).encode())for side in u.SIDES)


PINS=('c830eccd007e562fa2846284b47f6a27ef95a1c0dd7323d171abe2928200a65a',
      '02af97c24be79642a6107704812f39254dc7167a38c587831a20d89fb8b426e0')
SHA='b3cb417d56356a3f8e9b685edd68d81aa6d1fc01c07504e5b0baba4516f8bd85'
K,C,F='Kamaitachi','Charl','Firespit'
TITLES={K:(7,112,23),F:(7,82,9),C:(7,96,36),'Aim':(47,120,69)}
NORMAL=((154040,154060,K),(154099,154149,C),(154157,154182,K),(156040,156064,K),
        (156103,156116,C),(156124,156148,K),(157415,157468,F),(157507,157528,C),(157535,157588,F),
        (161039,161092,F),(161131,161152,C),(161159,161212,F),(162248,162316,C),
        (163051,163096,C),(163103,163156,F),(163591,163636,C),(163643,163696,F))
RETURN=(NORMAL[0],(154099,154286,C),(154294,154346,K),(154360,154526,C),(154534,154585,K))
PICKS={'battles':(154060,154126,157430,162292),'undo':(154178,154256,154492)}
UNDO=(154106,154174,154260,154328,154399,154415,154515,154580)
PHASE=(154039,154096,154098,154156,156039,156100,156102,156104,156106,156114,156118,156121,156123,
       156127,156135,156167,156188,157414,157504,157506,157534,161038,161128,161130,161158,162245,162247,
       163048,163050,163102,163588,163590,163642)
SLOTS=((0x91d,0x91e),(0x962,0x975),(0x982,0x983),(0x9a8,0x9ae),(0x9c4,0x9c6),
       (0x9fa,0x9fc),(0xa77,0xa96),(0x1f1e,0x1f69),(0x8280,0x82b0),(0x83cc,0x83cd),
       (0x8430,0x84e0),(0x8630,0x86e0),(0x8880,0x88b0),(0x8e30,0x8ed0),(0x9030,0x90d0))


def samples(paths,ticks,phase,logs,lo):
    changed=[]
    for t in ticks:
        a,b=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
        check(all(frame[33:37]==b'CPU:'and frame[92:96]==b'REG:'for frame in (a,b)),'Invalid CPU header')
        if a!=b:
            changed.append(t)
    check(tuple(sorted(changed))==phase,'Unexpected CPU changes '+str(changed))
    for t in sorted(int(p.stem[1:])for p in paths[0].glob('w*.bin')):
        pair=[(p/f'w{t}.bin').read_bytes()for p in paths]
        for ram,log in zip(pair,logs):
            check(len(ram)==131072 and r.sha(ram)==log[t-lo][13],'Detached WRAM '+str(t))
        check(all(any(a<=i<b for a,b in SLOTS)for i,(m,n)in enumerate(zip(*pair))if m!=n),
              'Outside renderer and stack '+str(t))
    return dict(count=len(ticks),active=changed)


def route(root,images,tape,shots,aligned=False):
    paths=paired(root,'cold')
    for p,img in zip(paths,images):
        linked(p,img)
        check(p.with_suffix('.keys').read_bytes()==tape,'Wrong cold inputs')
        col=(p/'field.tsv').read_bytes().splitlines()
        check((root/p.parent.name/'battles/field.tsv').read_bytes().splitlines()==col[153960:165251],
              'Battle clip detached from cold route')
    changes=[]
    for t,(left,right)in enumerate(zip_longest(*[(p/'field.tsv').read_bytes().splitlines()for p in paths])):
        check(left and right and int(left.split(None,1)[0])==t,'Missing cold tick')
        if left!=right:
            a,b=left.split(),right.split()
            check(a[:13]+a[14:]==b[:13]+b[14:]and len(a)==len(b)==15,'Gameplay delta '+str(t))
            changes.append(t)
    check(t+1==len(tape)==u.g.END and changes==list(range(154039,len(tape))),'Unexpected residual duration')
    for t in (*shots,len(tape)):
        left,right=[(p/f't{t}.png').read_bytes()for p in paths]
        check((left!=right)==any(i<=t<=j for i,j,_ in (LATE if aligned else NORMAL)),'Unexpected picture '+str(t))
    shots_set={*shots,*u.AT,len(tape)-1}
    logs=[{int(row.split()[0]):row.split()for row in (p/'field.tsv').read_text().splitlines()
           if int(row.split(None,1)[0])in shots_set}for p in paths]
    return dict(fields=len(tape),workspace=len(changes),cpu=samples(paths,u.AT,(),logs,0))


def label(raw,title,y0=0,y1=16,*,compact=False):
    top,right,pad=TITLES[title]
    anchor=32
    inset=3
    if compact and title==F:
        right,pad,anchor,inset=74,2,31,2
    ink,edge=x.d.p.oc.c.points(title)
    check(min(i for i,j in ink)+anchor-30==inset and right-1-anchor-max(i for i,j in ink)==pad,'Unexpected margins')
    for y in range(y0,y1):
        line=512*(top+y)
        for pos in range(30,right):
            i=line+2*pos
            pix=raw[i:i+2]
            # Parts of the transparent background equal the stroke shadow.
            check((pix==c.c.INK)==((pos-anchor,y)in ink) and
                  ((pos-anchor,y)not in edge or pix==c.c.EDGE),'Wrong pixels '+title+' '+str((pos,y)))


def panels(t,entry,undo,trial,compact=False):
    start,stop,title=entry
    label(trial,title,compact=compact)
    if title==F:
        yield 30,(80 if compact else 88),3,27
    else:
        yield 30,TITLES[title][1],7,23
    if title!=C or (undo and (154168<=t<154228 or 154408<=t<154468)):
        return
    first=8 if undo and t in (154167,154407)else 0
    last=8 if t==start or (undo and t in (154228,154468))else 16
    label(trial,'Aim',first,last)
    yield 30,120,47+first,47+last


def transient(a,b):
    old=tuple(a[9:11]+b[9:11])
    check(old in (('fd1181','0105','fd1183','0105'),('fd1500','0105','fd1501','0105'),
                  ('fd1502','0105','fd1503','0105'),('fe9dba','0118','fe9db6','0118')) or
          a[9]in ('fd2c2b','fd2c2c','fd2c2d')and a[10]=='0604'and b[10]=='0606'and
          (a[9]==b[9]or a[9]=='fd2c2b'and b[9]=='fd2c2c'),'Other pending transfer '+a[0])


def movie(root,key,images,tape,export,aligned=False,compact=False):
    undo=key=='undo'
    paths=paired(root,key)
    data=u.alternate(tape) if undo else tape[:165251]
    for path,img in zip(paths,images):
        linked(path,img)
        check(path.with_suffix('.keys').read_bytes()==data,'Unrelated clip')
    ticks=range(153961,len(data))
    boss=[c.c.log(p,'boss.tsv')for p in paths]
    logs=[c.c.log(p,'field.tsv')for p in paths]
    c.c.equal(*logs)
    check(all(len(log)==len(ticks)for log in boss)and all(len(log)==len(ticks)+1 for log in logs),'Short clip')
    cpu=samples(paths,UNDO if undo else u.PROBE,()if undo else LATER_PHASE if aligned else PHASE,logs,153960)
    streams=[c.c.STREAM(p/'screens.z',114688,ticks)for p in paths]
    changes=0
    transient_at=[]
    for z,t in enumerate(ticks):
        (i,m),(j,n)=[next(it)for it in streams]
        a,b=[log[z]for log in boss]
        check(t==i==j and a[:4]==[str(t),'256','224',r.sha(m)]and b[3]==r.sha(n)and
              a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Video or actor mismatch '+str(t))
        if a[9:11]!=b[9:11]:
            transient(a,b)
            transient_at.append(t)
        entry=next((entry for entry in (RETURN if undo else LATE if aligned else NORMAL)if entry[0]<=t<=entry[1]),None)
        if not entry:
            check(m==n,'Unexpected changed frame '+str(t))
            continue
        check(m!=n,'Missing label '+str(t))
        if t==entry[0]:
            check(a[6]==('153d'if t in ((154040,156040,161159)if aligned else (154040,156040,157415,161039))else'154c'),'Wrong requester')
        expected=bytearray(m)
        for left,right,top,bot in panels(t,entry,undo,n,compact):
            for line in range(top,bot):
                low,high=512*line+2*left,512*line+2*right
                expected[low:high]=n[low:high]
        check(expected==n,'Changed outside label '+str(t))
        if t in (LATER_PICKS if aligned else PICKS)[key]:
            for s,raw in zip(u.SIDES,(m,n)):
                c.export_picture(root/f'{t}-{s}.png',raw,export)
        changes+=1
    return dict(frames=len(ticks),visible=changes,cpu=cpu,drawing=transient_at)


def verify(root,base,trial,tape=None,shots=None,*,pins=PINS,export=False,aligned=False,compact=False):
    if tape is None:
        tape,shots=u.g.inputs(),u.g.SHOTS
    aligned=aligned or compact
    check((x.compact if compact else x.aligned if aligned else x.apply)(base)==trial==(root/'test.sfc').read_bytes(),'Other overlay')
    images=r.sha(base),r.sha(trial)
    check(pins==digests(root),'Unexpected capture digest')
    return dict(base=images[0],trial=images[1],controls=r.sha(tape),route=route(root,images,tape,shots,aligned),
                **{k:movie(root,k,images,tape,export,aligned,compact)for k in PICKS},**names(root,images,aligned,compact),**commands(root,images,aligned))


FINAL=u.ROOT/'final'
FINAL_SHA='cdcb2a153d494079db7636c60ca9c7078d64e571235e4b089dce74211eecc938'
ALIGNED=u.ROOT/'aligned'
ALIGNED_SHA='bb7d2beda68ae67ddc36b0128dc095b6735111ae22babc7cf8b6e7797d7e3cfe'
LATE=(*NORMAL[:6],(161159,161212,F),(161251,161272,C),(161279,161332,F),(162475,162496,C))
LATER_PHASE=(154039,154096,154098,154156,156039,156100,156102,156123,161158)
LATER_PICKS={**PICKS,'battles':(154060,154126,161178,162490)}
FLAX=u.ROOT/'flax-return'
FLAX_SHA='aad4f169142e2fb92555c6044cfdad09f7d448208dec04ec3b334be35d9a622c'


def external(folder,cart,*,root=FINAL,key='return',side='base'):
    """Bind a separate cold route to the paired proof without modifying either recording."""
    from . import flax
    tape,shots=flax.cold_inputs()
    paths=(folder/key,root/side/'cold')
    for p in paths:
        linked(p,r.sha(cart))
        check(p.with_suffix('.keys').read_bytes()==tape,'Unrelated external journey')
    names=['field.tsv',*[f't{t}.png'for t in (*shots,len(tape))],
           *[f'w{t}.bin'for t in shots],*[f's{t}.bin'for t in (u.g.ENTRY,u.g.END-1)]]
    for name in names:
        check((paths[0]/name).read_bytes()==(paths[1]/name).read_bytes(),'External replay mismatch '+name)
    return dict(sha=r.sha(cart),frames=len(tape),artifacts=len(names))


def gallery(root,aligned=False,compact=False):
    aligned=aligned or compact
    review=c.d.review
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Charl joins the search for Gon</title><style>{review.STYLE}
.zoom{{overflow:hidden;position:relative;aspect-ratio:2/1}}
.zoom img{{width:190%;position:absolute;max-width:none;margin:0}}</style><main>
<small>DAPHNE / PRIVATE COMBAT REVIEW</small>
<h1>Charl joins the search for Gon</h1>
<p>Paired emulator frames show the same party, equipment, cursor and opponents. The four new labels use the Steam wording. Click a picture for the native frame.</p>''']
    def pair(t,caption):
        page.append(f'<h3>{caption} · frame {t:,}</h3><section>')
        for s,title in zip(u.SIDES,('Before','After')):
            card=review.pic(root,root/f'{t}-{s}.png',title+' · '+caption)
            anchor=card[card.index('<a '):card.index('</figure>')]
            crop='<div class="zoom">'+anchor.replace('<img ','<img style="left:-12%;top:0" ')+'</div>'
            page.append(card.replace('</figcaption>','</figcaption>'+crop))
        page.append('</section>')
    pair(154126,'Charl and Aim')
    page.append('<p>Charl and Aim use the same left edge as Long Spear. Both player positions can target Kamaitachi and Firespit.</p>')
    pair(154060,'Kamaitachi')
    pair(161178 if aligned else 157430,'Firespit')
    if compact:
        page.append('<p>The letters in Firespit need 40 pixels. Extending the panel by 8 pixels leaves 2 clear pixels on either side. The flame tip next to the corner stays visible.</p>')
    else:
        page.append('<p>The first study extended the panel by 16 pixels. Its 3 and 9 pixel margins covered a small part of the flame tip in the later formation. The final study uses a shorter panel.</p>')
    pair(162490 if aligned else 162292,'Charl later in the search')
    page.append('<h2>Cancel and return</h2><p>This second controller path leaves the weapon command and returns twice. Defend replaces the row cleanly and Aim appears on each return.</p>')
    for t,title in zip(PICKS['undo'],('Defend','First return','Second return')):
        pair(t,title)
    return ''.join(page)+'</main></html>\n'


def publish(root,base,trial,tape=None,shots=None,*,pins=PINS,aligned=False,compact=False):
    result=verify(root,base,trial,tape,shots,pins=pins,export=True,aligned=aligned,compact=compact)
    (root/'index.html').write_text(gallery(root,aligned,compact))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


FINAL_PINS=('a310b20b3edb60ecdba3dfea50e292bfbf1ed9f8d69e791c315fc7dc53aabfee',
            'e82672b5c80d0e1255076440722b31eb5379a8349c9ba8332e2de86e7ad03cb4')
