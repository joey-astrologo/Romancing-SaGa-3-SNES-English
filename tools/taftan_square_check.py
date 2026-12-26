"""Read back all Loanne square windows, trigger flags, exits and controller recordings."""
import json
from PIL import Image,ImageChops
from . import taftan_square_run as u, taftan_square_probe as cpu, hibiscus_military_check as ink
from .remaster import check

n,r,s=u.n,u.r,u.s
F=s.FINAL


def trace(folder,digest,plan):
    key,num,tape,shots,changes=plan
    check((folder/'sha256.txt').read_text().strip()==digest and
          folder.with_suffix('.keys').read_bytes()==tape,'Wrong town controller or build')
    core=json.loads((folder/'core.json').read_text())
    check(core['core']=='Snes9x' and core['frames']==len(tape)-u.START and
          core['captures']=={str(i-u.START):f't{i}'for i in [*shots,len(tape)]},'Wrong town capture list')
    rows=[v.split()for v in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-u.START and all(len(v)==15 and int(v[0])==t and int(v[14])==tape[t]
        for t,v in enumerate(rows,u.START)),'Wrong town trace')
    ram={}
    for t in [u.START,*shots,len(tape)-1]:
        data=(folder/f'w{t}.bin').read_bytes()
        check(len(data)==0x20000 and rows[t-u.START][12:14]==[r.sha(data[0xf000:0xf500]),r.sha(data)],
              'Changed town memory')
        ram[t]=data
    start=bytearray((u.ROOT/'town/w224080.bin').read_bytes())
    for pos,raw in changes:
        start[pos:pos+len(s.h(raw))]=s.h(raw)
    check(start==ram[u.START],'Different initial state '+key)
    return rows,ram


def joined(folder,trial,digest,*,reference=F):
    check(r.sha(trial)==digest,'Wrong joined image')
    for where,raw in s.event(n.read())['edits']:
        check(trial[where:where+len(raw)]==raw,'Changed town bytes')
    counts=dict(visits=0,screens=0,frames=0)
    for plan in u.plans(True):
        key,num,tape,shots,changes=plan
        a,b=[path/'trial'/key for path in (reference,folder)]
        trace(a,s.SHA,plan)
        trace(b,digest,plan)
        for name in ['core.json','field.tsv',*[f't{t}.png'for t in [*shots,len(tape)]]]:
            check((a/name).read_bytes()==(b/name).read_bytes(),'Different joined output '+key+' '+name)
        counts['visits']+=1
        counts['screens']+=len(shots)+1
        counts['frames']+=len(tape)-u.START
    return counts


ORIGIN={0x459:(40,31),0x45a:(16,15),0x45b:(16,143),0x45c:(16,143),0x45d:(16,143),0x45e:(16,79),
        0x45f:(40,31),0x460:(16,15),0x461:(40,31),0x462:(16,23),0x463:(16,143),0x464:(16,23)}


def shot(path,tick):
    image=Image.open(path/f't{tick}.png').convert('RGB')
    check(image.size==(256,224),'Wrong frame dimensions')
    return image


def artwork(image,plan,page):
    key,num,_,_,changes=plan
    current=dict(changes).get(0xf000)
    def display(char):
        if char not in s.NAME:
            return char
        label,id_,raw=s.NAME[char]
        if f'{id_:02x}'!=current:
            return label
        supplied=key.split('-')[-1] if key.startswith('royal-') else 'Luna'if key.startswith('court-')else'WWWWWWWW'
        return label if supplied in ('typed','stock')else supplied
    active=[(k,rows)for k in s.LINES[num]for rows in s.PAGES[k]]
    targets=[page]if page!=1 or num!=0x461 else [0,1]
    widths=[]
    boxes=[]
    for idx in targets:
        k,rows=active[idx]
        x,y=(16,31) if key=='inside'else (64,135)if k==48863 else ORIGIN[num]
        boxes.append((x,y,x+(144 if x>16 else 224),y+(48 if x>16 else 64)))
        for line,text in enumerate(rows):
            mask=ink.ink(''.join(display(c)for c in text))
            width=max(dx for dx,dy in mask)+1
            check(width<=(144 if x>16 else 208),'Line extends past window')
            top=y+16*line
            ink.expect(image,(x,top,x+width+1,top+16),mask)
            widths.append(width)
    return widths,boxes


def visit(root,control,trial,events):
    key,num,tape,shots,changes=trial
    left,right=root/'control'/key,root/'trial'/key
    a,old=trace(left,n.SHA,control)
    b,new=trace(right,s.SHA,trial)
    check(len(a)==len(b),'Changed duration')
    extra=[]
    depth=0
    for x,y in zip(a,b):
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Gameplay changed '+key+' '+x[0])
        if x[14]!=y[14]:
            check((x[14],y[14])==('255','8'),'Unexpected input')
            extra.append(int(x[0]))
        if x[8]!=y[8]:
            check((x[8],y[8])==('1','0')and 0x7ed56d<=int(x[5],16)<=0x7ed575,'Wrong call depth')
            depth+=1
        if x[5:7]!=y[5:7]:
            start,end=events[int(y[1],16)]
            check(start<=int(y[5],16)<=end and int(y[6],16)==end&65535,'Unexpected text address')
    check(extra==(list(range(shots[0]+20,shots[0]+23))if num in (0x45c,0x45e,0x462)else []),
          'Different manual advances')
    check(all(old[t][0xf000:0xfb00]==new[t][0xf000:0xfb00]for t in old),'Changed inventory')
    exits=[int(y[0])for x,y in zip(b,b[1:])if x[7]=='1'and y[7]=='0']
    check(exits==[shots[-1]+(30 if num==0x461 and key!='silence'else 26)],'Exit timing '+key)
    if num==0x462:
        tick=225655-u.START
        check(new[u.START][0xf475]==16 and new[shots[0]][0xf475]==144 and
              b[tick-1][12]!=b[tick][12]and a[tick][5]=='FB22FA','Lost Mt. Taftan flag')
    phase=root/'anim/-1'/key
    if key in ('inside','462'):
        ref=trace(phase,n.SHA,u.phase_plan(key))[0]
        check(a[:-1]==ref,'Changed one-frame reference')
    measures=[]
    for page,t in enumerate([*shots,len(tape)]):
        before,after=shot(left,t),shot(right,t)
        boxes=[]
        if page<len(shots):
            check(b[t-u.START][1]==f'{num:03X}'and b[t-u.START][7]=='1','Unexpected town event')
            widths,boxes=artwork(after,trial,page)
            measures.append(widths)
        shift=(key,t)in (('462',225948),('462',226228),('inside',226230))
        delta=ImageChops.difference(before,after)
        for box in boxes:
            delta.paste((0,0,0),box)
        if shift:
            check(delta.getbbox()=={225948:(182,91,185,94),226228:(32,0,186,91),
                                    226230:(58,36,70,47)}[t],'Unexpected animation extent')
            delta=ImageChops.difference(shot(phase,t-1),after)
            for box in boxes:
                delta.paste((0,0,0),box)
        check(not delta.getbbox(),'Different surroundings '+key+' '+str(t))
    return dict(event=f'{num:X}',frames=len(b),exit=exits[0],depth=depth,added=extra,
                assisted=bool(changes),widths=measures,shots=shots)


def verify(root=F):
    cart=(root/'test.sfc').read_bytes()
    base=n.read()
    info=s.event(base)
    check(r.sha(cart)==s.SHA and cart==s.p.q.yew.join(base,base,info['edits']),'Changed town build')
    checks=cpu.proof(root,cart)
    for side,digest in (('trial',s.SHA),('control',n.SHA)):
        path=root/'approach'/side
        check((path/'sha256.txt').read_text().strip()==digest and (path/f's{u.START}.bin').read_bytes()==u.TOWN.read_bytes()
              and path.with_suffix('.keys').read_bytes()==u.TAPE+b'\xff'*10,'Different town entrance')
    cases={}
    for x,y in zip(u.plans(False),u.plans(True)):
        key,num,tape,shots,changes=y
        cases[key]=visit(root,x,y,info['events'])
        if num in (0x45f,0x460,0x462,0x463,0x464):
            ref,combined=root/'plain/trial'/key,root/'trial'/key
            trace(ref,s.PLAIN,y)
            for name in ['field.tsv','core.json',*[f't{t}.png'for t in [*shots,len(tape)]]]:
                if num==0x463 and name=='field.tsv':
                    # 45B is a new selector only on the full trial. It tests the
                    # rumor flag for one sample before entering the shared 463.
                    aa,bb=[(d/name).read_bytes()for d in (ref,combined)]
                    check(r.sha(aa)=='0e9dec27f4dc140e05915a9f671d43ba6346403407d6b9fa475a216d7758b01d'
                          and r.sha(bb)=='c6c16213c9053a48b8809430204d635dbf63f615d75974cd16396c916dc0d1f5',
                          'Different precursor')
                    for i,j in zip(aa.decode().splitlines(),bb.decode().splitlines()):
                        v,w=i.split(),j.split()
                        check(v[:5]+v[7:13]+v[14:]==w[:5]+w[7:13]+w[14:]and (v[5:7]==w[5:7]or
                              v[0]=='224226'and v[5:7]==['FB21A8','21D1']and w[5:7]==['4FD7E5','D8D4']),
                              'Changed rumor trigger')
                else:
                    check((ref/name).read_bytes()==(combined/name).read_bytes(),'Changed ordinary visit')
    for side in ('control','trial'):
        path=root/'flag'/side/'462'
        check((path/'field.tsv').read_bytes()==(root/side/'462/field.tsv').read_bytes(),'Different Taftan visit')
        for tick,value in ((225654,0x10),(225655,0x90)):
            recorded=(path/f'w{tick}.bin').read_bytes()
            row=(path/'field.tsv').read_text().splitlines()[tick-u.START].split()
            check(r.sha(recorded)==row[13]and recorded[0xf475]==value,'Wrong Taftan flag tick')
    for actor in (5,6):
        for t in cases['45C']['shots']:
            check(shot(root/f'trial/royal-{actor}-stock',t).tobytes()==shot(root/f'trial/royal-{actor}-typed',t).tobytes(),
                  'Typed and default royal name differ')
    return dict(cases=cases,sha=s.SHA,plain=s.PLAIN,parent=n.SHA,cpu=checks,visits=len(cases),
                unassisted=sum(not v['assisted']for v in cases.values()),screens=sum(1+len(v['shots'])for v in cases.values()),
                frames=sum(v['frames']for v in cases.values()),records=len(s.RECORDS))


def gallery(root=F):
    from .fennel_preview import header,pic
    result=verify(root)
    html=[header('Around Loanne','PRIVATE SCRIPT STUDY').replace('FENNEL','NIGELLA'),'''
<p>Ellen leaves the palace, talks to the townspeople and visits two houses. Select an image for the original 256 × 224 capture. Each pair shows Nigella on the left and the English trial on the right.</p>
<nav><a href="#houses">Houses</a><a href="#flag">Taftan unlock</a><a href="#roles">Story branches</a><a href="#names">Name widths</a></nav>
<aside>Eight controller visits start at a verified checkpoint. Twenty-four additional comparisons temporarily set role, name or story values. Every pair uses the same final confirmation time. The game pauses once more in three English scripts to follow Steam’s pacing.</aside>''']
    def pair(key,title,section=True):
        data=result['cases'][key]
        if section:
            label='Assisted'if data['assisted']else'Controller'
            html.append(f'<h3>{title}</h3><small>{label} · {data["event"]} · movement returns at {data["exit"]:,}</small>')
        for page,t in enumerate(data['shots']):
            label='After the extra pause'if page==1 and data['added']else'English trial'
            html.append('<section>'+pic(root,root/f'control/{key}/t{t}.png',f'Nigella · {t:,}')+
                        pic(root,root/f'trial/{key}/t{t}.png',f'{label} · {t:,}')+'</section>')
    html.append('<h2>In the square</h2>')
    pair('460','48838 · A drink for the heroes of Sinon')
    pair('45B','48759 · Baron Godwin')
    pair('45C','48773 and 48789 · The royal siblings')
    pair('45D','48802 · Mikhail’s concern')
    pair('45E','48815 · Monika’s admirers')
    html.append('<h2 id="houses">Inside the two houses</h2>')
    pair('inside','48773 and 48789 · The same comments indoors')
    pair('464','48895 · A tale told once too often')
    pair('462','48872 · Why the climber stopped')
    html.append('''<h2 id="flag">When Mt. Taftan unlocks</h2><p>Both cartridges set the mountain flag on frame 225,655. Steam divides the climber’s story into two pages. The English player advances the first one on 225,788 and both return to play on 225,974. At the end, the clock and party still match. The room animation matches the Japanese recording one frame earlier.</p><section>''')
    html.extend([pic(root,root/'anim/-1/462/t226227.png','Nigella · 226,227'),
                 pic(root,root/'trial/462/t226228.png','English · 226,228'),'</section>',
                 '''<h2 id="roles">Alternate story branches</h2>
<p>The following approaches use the same residents. Temporary story flags expose their alternate speeches. These cases verify the branches without claiming that Ellen can normally see every outcome.</p>'''])
    for k,label in [('459','48726 · Appeal to Mikhail'),('45A','48740 · The call to arms'),('45F','48831 · An inaccessible palace'),
                    ('461','48853 and 48863 · Mistaken identity'),('silence','48853 · No second speaker'),
                    ('463','48886 · Rumor about Buné')]:
        pair(k,label)
    html.append('''<h2 id="names">Mikhail and Monika</h2>
<p>These assisted tests replace the current actor and use the game’s keyboard spellings. Each name changes only its own words. The first two pictures for each actor match pixel for pixel. On the widest name, the royal lines measure at most 156 pixels. The narrow appeal and reply also fit eight Ws.</p>''')
    for who,label in ((5,'Mikhail'),(6,'Monika')):
        html.append(f'<h3>{label}</h3><section>')
        for name,caption in [('stock','Default'),('typed','Typed'),('I','I'),('Luna','Luna'),('WWWWWWWW','Eight Ws')]:
            key=f'royal-{who}-{name}'
            html.append(pic(root,root/f'trial/{key}/t224709.png',caption))
        html.append(pic(root,root/f'trial/court-{who}/t224889.png','Royal audience · final page')+'</section>')
    for k in ('wide-459','wide-45A','wide-45B','wide-45D','wide-45E','wide-461'):
        pair(k,'Eight Ws · '+k[-3:])
    html.append('<p><a href="results.json">All measurements</a> · 32 pairs · 35,149 field samples and 95 pictures per cartridge.</p></main>')
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(html))
    return root/'index.html'
