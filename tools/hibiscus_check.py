"""Validate the actual menu glyphs, number units, input boundary and return."""
import json
from itertools import groupby
from PIL import ImageChops
from . import carob_check,gardenia_check as previous,hibiscus_run as run
from .fennel_preview import STYLE,pic
from .remaster import check

h=run.h
r=h.r
ROOT=run.PAIRED
UNIT={0x591e:(5,1),0x5922:(6,10000),0x592c:(2,100000000)}


def readout(control,trial):
    # Read the native formatter's output rather than redoing a division.
    old=int.from_bytes(control[0xd522:0xd524],'little')
    slots,scale=UNIT[old]
    raw=control[0xd56d:0xd56d+2*slots]
    check(control[0xd524:0xd527]==h.h('fc3259')and trial[0xd56d:0xd56d+len(raw)]==raw,
          'Changed source digits')
    digits=''
    for first,value in zip(raw[::2],raw[1::2]):
        if first==0x20 and not digits and not value:
            continue
        check(first==0x23 and value<10,'Bad amount glyph')
        digits+=str(value)
    n=int(digits)*scale
    target={1:0x9bd7 if n==1 else 0x9bd5,10000:0x9bf1,100000000:0x9be7}[scale]
    check(trial[0xd522:0xd527]==target.to_bytes(2,'little')+h.h('53fd9b'),'Wrong amount continuation')
    return n,scale


def panel(image,record,amount,scale,pitch):
    expected=set()
    def add(word,x,y):
        offsets=h.batch.latin.compose(word,h.batch.FONT)[0]
        expected.update((x+i,y+j)for i,j in offsets)
    lines=[]
    for k,y,addr in ((0x911,143,0xf4e6),(0x912,159,0xf4e7),(0x913,175,0xf4e2)):
        values=h.LABELS[k]
        index=next((j for j,t in enumerate(h.THRESHOLDS,1)if record[addr]>=t),7)
        add('・ '+values[0][1:].rstrip(),15,y)
        add(values[index],80,y)
        lines.extend([h.LINES[k][0],h.LINES[k][index]])
    add('・ Funds:',15,191)
    if scale==100000000:
        digits=f'{amount//1000000:,}'
        for char,x in zip(reversed(digits),(87,80,73,70,63)):
            add(char,x,191)
        add('million',96,191)
        add(' aurums',128,191)
        text=digits+' million aurums'
    else:
        digits=f'{amount:,}'
        x=135
        for i,char in enumerate(reversed(digits)):
            if i:
                x-=4 if char==','else pitch
            add(char,x,191)
        unit=' aurum'if amount==1 else ' aurums'
        add(unit,144,191)
        text=digits+unit
    got={(x,y)for y in range(143,207)for x in range(16,240)if image.getpixel((x,y))==(255,255,255)}
    check(got==expected,f'Different status ink {text} {len(got^expected)} {sorted(got^expected)[:5]}')
    return text,lines+[53716,53737]


def trace(folder,sha,tape,shots):
    check((folder/'sha256.txt').read_text().strip()==sha and folder.with_suffix('.keys').read_bytes()==tape,
          'Wrong tape or cartridge')
    frames=json.loads((folder/'core.json').read_text())
    check(frames['core']=='Snes9x'and frames['frames']==len(tape)-run.SEAT and
          frames['captures']=={str(i-run.SEAT):f't{i}'for i in [*shots,len(tape)]},'Changed frame list')
    rows=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-run.SEAT and all(len(x)==15 and int(x[0])==i and
          int(x[14])==tape[i]for i,x in enumerate(rows,run.SEAT)),'Changed samples')
    memory={}
    for t in (run.SEAT,136325,136565,136625,*shots,len(tape)-1):
        ram=(folder/f'w{t}.bin').read_bytes()
        check(len(ram)==131072 and [r.sha(ram[0xf000:0xf500]),r.sha(ram)]==rows[t-run.SEAT][12:14],
              'Invalid memory sample')
        memory[t]=ram
    check(memory[136325][0xf484:0xf486]==h.h('0c00')and memory[136325][0xf000]==0,'Wrong throne access')
    return rows,memory


def timings(old,new):
    check(all(a[2:5]+a[7:8]+a[9:13]==b[2:5]+b[7:8]+b[9:13]for a,b in zip(old,new)),
          'Changed scene, position, activity, random cursor, clock, purse or party')
    turns=0
    remaining=0
    for i,(a,b)in enumerate(zip(old,new)):
        check((a[5]=='FC58E3')==(b[5]=='539B90') and (a[5]=='FC5932')==(b[5]in ('539BFD','539BE3')),
              'Changed panel entry or exit')
        if a[5]=='FC5932':
            turns+=1
        if a[1]!=b[1]:
            check((a[1],b[1])in (('912','911'),('913','912')),'Wrong status progression')
            remaining+=1
        if a[8]!=b[8]:
            check(a[1]in ('911','912','913')and b[1]in ('911','912','913')and
                  abs(int(a[8])-int(b[8]))==1,'Changed unrelated call depth')
        if a[5]!=b[5]:
            check(a[5]in ('FC58E5','FC58E7')or a[1]in ('90F','911','912','913'),'Wrong non-status cursor')
    check(turns>=1 and remaining==turns*6,'Changed count of status redraws')
    before,after=[[int(a[0])for a in rows if a[5]=='539290']for rows in (old,new)]
    check(before==after and before,'Different government wait')
    return turns,before[0]


def pair(root,name,tape,shots,amount,level,*,pitch=8):
    side,digest=('trial',h.SHA)if pitch==8 else('narrow',h.NARROW)
    paths=[root/d/name for d in ('control',side)]
    (old,ctrl),(new,trial)=[trace(p,sha,tape,shots)for p,sha in zip(paths,(h.PARENT,digest))]
    turns,wait=timings(old,new)
    result=dict(name=name,pitch=pitch,wait=wait,frames=len(new),screens=len(shots)+1,draws=turns,
                end=new[-1][1],active=int(new[-1][7]))
    touch=name.startswith('tap-')
    if touch:
        _,tick,length=name.split('-')
        result['accepted']=not result['active']
        check(result['accepted']==(int(tick)+int(length)>136680) and wait==136678,'Missed boundary cancel')
    else:
        a,b=ctrl[shots[0]],trial[shots[0]]
        displayed,scale=readout(a,b)
        actual=int.from_bytes(b[0xf31c:0xf320],'little')
        check(actual==(amount or 0),'Different treasury')
        if amount is not None:
            check(all(b[p]==level for p in (0xf4e2,0xf4e6,0xf4e7))and not result['active'],'Wrong condition')
        result.update(displayed=displayed,funds=actual,scale=scale)
    for tick in [*shots,len(tape)]:
        im1,im2=[previous.pixels(p/f't{tick}.png')for p in paths]
        diff=ImageChops.difference(im1,im2)
        if touch:
            visible=tick==136640 or result['active']
        elif tick==len(tape):
            visible=name=='diplomacy-2'
        else:
            visible=(name,tick)!=('help',136995)
        if visible:
            if not touch:
                text,records=panel(im2,b,displayed,scale,pitch)
                result.update(records=records,text=text)
            diff.paste((0,0,0),(16,143,240,207))
        check(not diff.getbbox(),f'Unexpected pixels {name} {tick} {diff.getbbox()}')
    return result


def verify(root=ROOT):
    base=h.parent()
    info=h.event(base)
    cart=h.build(base)
    check((root/'test.sfc').read_bytes()==cart and r.sha(cart)==h.SHA and
          r.sha(h.build(base,7))==h.NARROW,'Changed government study')
    carob_check.selectors(info,root/'control',h.PARENT,root/'trial',h.SHA,h.NATIVE,84)
    cases=[pair(root,*args)for args in run.cases()]
    narrow=[pair(root,*args,pitch=7)for args in run.cases()if args[3]in run.COMPARE]
    check(sorted({line for v in cases for line in v.get('records',[])})==h.RECORDS and
          {v['scale']for v in cases if 'scale'in v}=={1,10000,100000000},'Missing branch')
    return dict(parent=h.PARENT,sha256=h.SHA,events=sorted(h.NATIVE),records=h.RECORDS,formats=h.FORMATS,
                cases=cases,comparison=narrow,**{k:sum(v[k]for v in cases)for k in ('screens','frames','draws')})


def gallery(data,root=ROOT):
    check(data['sha256']==h.SHA and len(data['cases'])==53,'Incomplete comparison')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>{STYLE}table{{border-collapse:collapse}}td,th{{border-bottom:1px solid #3b616c;text-align:left;padding:.5em}}
.crop{{width:100%;aspect-ratio:8;overflow:hidden}}.crop img{{margin:0;transform:translateY(-78.13%)}}</style>
<title>Hibiscus · Government indicators</title><main>
<small>ROMANCING SAGA 3 / HIBISCUS / PRIVATE EMULATOR TRIAL</small>
<h1>How Loanne is doing</h1>
<nav><a href="#ratings">Ratings</a><a href="#spacing">Number spacing</a>
<a href="#balance">Treasury boundaries</a><a href="results.json">Measurements</a></nav>
<p>The panel below the decisions now shows Populace, Industry, Prestige and Funds. Each indicator has its own line. All three ratings change with the original SFC thresholds.</p>
<aside>53 assisted visits · {data['frames']:,} paired frames · {data['screens']*2} scheduled screenshots
<br>All menu waits, input outcomes and party samples match. We used Julian’s throne checkpoint and temporary story flags. Some tests also set the three ratings and treasury to show the different labels.</aside>''']

    def pair(name,tick,title):
        body.append('<section>')
        for side,tag in (('control','Iris'),('trial','Hibiscus')):
            body.append(pic(root,root/side/name/f't{tick}.png',f'{tag} · {title}'))
        body.append('</section>')

    pair('military',136836,'The work menu')
    body.append('<h2 id="ratings">From Angry to Joyous</h2>')
    examples=[(0,'Angry'),(1,'Upset'),(1000,'Dissatisfied'),(10000,'Indifferent'),
              (49999,'Content'),(50001,'Happy'),(100000,'Joyous')]
    for amount,title in examples:
        pair('funds-'+str(amount),136795,title)
    body.append('''<h2 id="spacing">Spacing in the Funds row</h2>
<p><strong>Recommendation · B</strong> uses an eight-pixel step for ordinary amounts. Its six-pixel digits leave two clear columns. A uses a seven-pixel step and leaves one. The widest nine-digit result, 100,000,000, fits B’s 80-pixel field exactly from its leftmost ink to the reserved gap before the unit. At a ten-pixel step it would run outside the field. This is a regular 256-pixel dialogue window.</p>''')
    for amount in (9999,10000,99999999,100010000):
        body.append('<section>')
        for side,title in (('narrow','A · 7 px'),('trial','B · 8 px · recommended')):
            link=f'{side}/funds-{amount}/t136795.png'
            desc=title+' · treasury '+f'{amount:,}'
            body.append(f'<figure><figcaption>{desc}</figcaption><a href="{link}"><div class="crop"><img src="{link}" alt="{desc}"></div></a></figure>')
        body.append('</section>')
    body.append('''<p>Click a row for the full screenshot. The abbreviated millions share one layout on both trials. Two cells give 32 pixels for four digits and a comma. The seven-pixel step between the final digits leaves three clear columns before “million” and five more before “aurums”.</p>''')
    pair('funds-1200000000',136795,'1,200 million')
    pair('funds-4294967295',136795,'Maximum injected 32-bit balance')
    body.append('''<h2 id="balance">Why the amount can look low</h2>
<p>The game sometimes shows a lower rounded value than the stored number. At exactly 50,000 it supplies four units of ten thousand. At exactly 100,000,000 it supplies 9,999. The translation follows those results. The stored balance stays the same. These inherited boundary cases are flagged for review.</p>''')
    pair('funds-50000',136795,'50,000 stored')
    pair('funds-100000000',136795,'100,000,000 stored')
    body.append('<details><summary>All 26 treasury probes</summary><table><tr><th>Stored</th><th>Displayed</th><th>First waiting frame</th></tr>')
    for row in data['cases']:
        if row['name'].startswith('funds-'):
            body.append(f'''<tr><td>{row['funds']:,}</td><td><a href="trial/{row['name']}/t136795.png">{row['text']}</a></td><td>{row['wait']:,}</td></tr>''')
    body.append('''</table></details><h2>Returning from Help</h2>
<p>The original help text remains Japanese. When it closes, the translated indicators return with the same values.</p>''')
    pair('help',137245,'After Help')
    body.append('</main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(body))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
