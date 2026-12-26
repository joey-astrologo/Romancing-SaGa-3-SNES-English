"""Check every paired input, screen, restored command and ordinary win."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import zip_longest
import json

from . import jasmine_run as run, jasmine_cancel as q, jasmine_draw as draw, dahlia_check as d
from .remaster import check

j,r,c=q.j,q.j.r,d.c
ROOT=j.ROOT/'final'
CASES=('cycle','restore',*j.ROWS)
PINS={
    'katarina':('bb2c417855bdde700b74bb6dc52e4ab63182519888316c0183755169c1727723',
                'fc7438ff30fec04e1e90b8e79860542dcb4e68f3bad324c74089c5faa51ad189'),
    'khalid':('018f7d7299f3063a572f4ac452a11f0929bcad57eec1546ab864addaa13698e2',
              '8fe261fff595bace6c52b84946d98aa98e93094413b36e50e70c3b62eda0ebc9')}
SHOTS={'cycle':(102,162,222,282,462),'restore':(162,222,402,582,762,1062)}
NATIVE={('katarina','strike',1906):('fe9d76','fe9d72'),('khalid','staff',617):('fe9d76','fe9d7a')}
CLOCKS={
    'staff':[-4,-2],'staffsecond':[-4,-2],'crush':[64,58],'crushsecond':[-14,-14],
    'heal':[64,58],'healsecond':[-14,-14],'strike':[4,16],'strikesecond':[4,16],
    'sun':[-14,-6],'sunsecond':[-14,-8],'stafffirst':[876,918],'staffbank':[386],
    'staffwidth':[634,636],'stafforigin':[1014,972],'staffsize':[678,684],
    'sunfirst':[926,982],'sunbank':[110],'sunwidth':[700,726],'sunorigin':[1206,1216],
    'sunsize':[708,668],
}


@lru_cache(None)
def points(title):
    ink=j.p.f.brook.latin.compose(title,j.p.f.brook.batch.FONT)[0]
    outline={(x+dx,y+dy)for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    return ink,outline


def offset(case,n):
    sun=(case=='sun'and n>200)or(case=='cycle'and n>410)or(case=='restore'and n>900)
    arrival=({'sun':262,'cycle':442,'restore':922}[case]if sun else 87)
    departure={'cycle':482 if sun else 302,'restore':1082 if sun else 782,'sun':0 if sun else 122}.get(case,0)
    dx=0
    if arrival<=n<arrival+8:
        dx=max(32,224-32*(n-arrival))
    elif departure and departure<=n<=departure+3:
        dx=-32*(n-departure+1)
    return sun,dx


def frame(case,n,x,y):
    sun,dx=offset(case,n)
    rows=('sun',)if sun else ('staff','crush','heal','strike')
    top=31
    bottom=top+len(rows)*16
    check(x[:512*top]==y[:512*top]and x[512*bottom:]==y[512*bottom:],'Changed command height')
    lo=max(0,30+dx)
    hi=min(256,(120 if sun else 168)+dx)
    for row,tag in enumerate(rows):
        ink,edge=points(j.ROWS[tag][3])
        # The game transfers one eight-pixel strip at a time. The top
        # half of Defend can be present while the rest is still in flight.
        for half in (0,8):
            pos=512*(top+row*16+half)
            if x[pos:pos+4096]==y[pos:pos+4096]:
                continue
            for v in range(half,half+8):
                k=(top+row*16+v)*512
                check(x[k:k+2*lo]==y[k:k+2*lo]and x[k+2*hi:k+512]==y[k+2*hi:k+512],
                      'Changed outside the moving panel')
                for u in range(max(lo,32+dx),hi):
                    point=(u-32-dx,v)
                    pix=y[k+u*2:k+u*2+2]
                    check((pix==c.INK)==(point in ink)and (point not in edge or pix==c.EDGE),
                          f'Changed ink or outline on {tag} at {case} +{n}, {point}')


def export_picture(dest,raw,export):
    with TemporaryDirectory()as tmp:
        path=Path(tmp)/'sample.png'
        c.c.z.gate.a.CORE.png(path,raw,256,224,512,2)
        if export:
            dest.write_bytes(path.read_bytes())
        check(dest.read_bytes()==path.read_bytes(),'Wrong preview '+dest.name)


def sequence(root,hero,case,export,hashes):
    dirs=[root/'buttons'/hero/case/k for k in ('control','trial')]
    tape=run.script(hero,case)
    for path,digest,pin in zip(dirs,(j.PARENT,q.SHA),hashes):
        check((path/'sha256.txt').read_text().strip()==digest and path.with_suffix('.keys').read_bytes()==tape,
              'Changed recording or controller')
        pin.update(bytes.fromhex(d.digest(path)))
    fields=[c.log(p,'field.tsv')for p in dirs]
    c.equal(*fields)
    ticks=range(run.START[hero]+1,len(tape))
    check(len(fields[0])==len(ticks)+1,'Short route')
    ledgers=[c.log(p,'boss.tsv')for p in dirs]
    visible=0
    check(all(len(x)==len(ticks)for x in ledgers),'Short battle')
    for i,((t,x),(u,y))in enumerate(zip_longest(*(c.STREAM(p/'screens.z',114688,ticks)for p in dirs))):
        n=t-run.CHOOSE[hero]
        a,b=[log[i]for log in ledgers]
        check(t==u and a[:4]==[str(t),'256','224',r.sha(x)]and b[3]==r.sha(y),'Wrong frame')
        check(a[:3]+a[5:9]+a[11:]==b[:3]+b[5:9]+b[11:],'Changed battle actor or random state')
        if a[9:11]!=b[9:11]:
            key=hero,case,n
            if key in NATIVE:
                check((a[9],b[9])==NATIVE[key]and a[10]==b[10]and x==y,'Native cursor')
            else:
                check(any(all(0<=int(v[9],16)-0xfd0000-src<=size for v in (a,b))
                          for src,_,_,_,_,size,_ in j.ROWS.values()),'Unrelated source movement')
        if x!=y:
            visible+=1
            frame(case,n,x,y)
        if n in SHOTS.get(case,()):
            for tag,raw in [('control',x),('trial',y)]:
                export_picture(root/f'{hero}-{case}-{n}-{tag}.png',raw,export)
    return dict(frames=len(ticks),visible=visible)


def verify(root=ROOT,*,export=False):
    check(q.apply(j.pilot.read())==(root/'test.sfc').read_bytes(),'Wrong Jasmine cartridge')
    for key in ('route','fight','khalid'):
        check((root/key/'sha256.txt').read_text().strip()==q.SHA and d.digest(root/key)==d.PINS[key][1],
              'Changed ordinary route '+key)
    shifts=draw.verify(root,q.SHA)
    check(all(delta==CLOCKS.get(key,[0,0])for key,delta in shifts.items()),'Unexpected clock displacement')
    result=dict(parent=j.PARENT,trial=q.SHA,mesen=shifts,ordinary=19586,frames=0,visible=0)
    for hero in run.START:
        hashes=sha256(),sha256()
        data={case:sequence(root,hero,case,export,hashes)for case in CASES}
        check(tuple(h.hexdigest()for h in hashes)==PINS[hero],'Changed logs or memory captures on '+hero)
        result[hero]=data
        for name in ('frames','visible'):
            result[name]+=sum(v[name]for v in data.values())
    return result


def gallery(data,root=ROOT):
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Jasmine · Mikhail’s battle commands</title>
<style>{d.review.STYLE}h3{{font-size:1.06rem}}.crop{{position:relative;overflow:hidden;aspect-ratio:160/80;margin:.5em 0}}
.crop img{{position:absolute;left:-10%;top:-30%;width:160%;margin:0}}</style>
<main><small>ROMANCING SAGA 3 / JASMINE / PRIVATE COMMAND STUDY</small>
<h1>Mikhail’s staff and sun magic</h1>
<p>Mikhail acts third on Katarina’s route and second on Khalid’s. Cycling through his equipment with Right exposes the same five commands in both orders. The menu still uses its original size and shows the original costs.</p>
<p><b>Staff of Vivacity</b> keeps both five-pixel word gaps. One more tile carries the end of the y and its outline. The first transfer clipped two letter columns.</p>
<aside>These Snes9x comparisons resume each opening from a recorded controller run. Select a frame to see it at its original size.</aside>''']
    def pair(hero,case,n,title,detail=False):
        html.append(f'<h3>{title} · frame {run.CHOOSE[hero]+n:,}</h3><section>')
        for tag,label in (('control','Iris pilot · Japanese'),('trial','Jasmine · Steam English')):
            card=d.review.pic(root,root/f'{hero}-{case}-{n}-{tag}.png',label)
            if detail:
                zoom='<div class="crop">'+card[card.index('<a '):card.index('</figure>')]+'</div>'
                card=card.replace('</figcaption>','</figcaption>'+zoom)
            html.append(card)
        html.append('</section>')
    for hero in run.START:
        html.append(f'<h2>{hero.title()}’s route</h2>')
        pair(hero,'cycle',102,'Staff of Vivacity',True)
        pair(hero,'cycle',462,'Sunshine')
        html.append('<details><summary>Costs and cursor on the other three rows</summary>')
        for key,n in zip(('crush','heal','strike'),(162,222,282)):
            pair(hero,'cycle',n,j.ROWS[key][3])
        html.append('</details><details><summary>Returning from Defend with B</summary>')
        pair(hero,'restore',162,'Defend selected')
        for key,n in zip(j.ROWS,(222,402,582,762,1062)):
            pair(hero,'restore',n,j.ROWS[key][3]+' restored')
        html.append('</details>')
    html.append(f'''<h2>What was checked</h2><p>Fourteen controller comparisons covered {data["frames"]:,} paired frames.
The {data["visible"]:,} changed frames stayed within the command rows. Party data, random cursor, actor order and inputs matched. A further {data["ordinary"]:,} recorded frames from the ordinary victories matched exactly.</p>
<p>Thirty assisted Mesen checks covered the ten command placements, eight earlier commands and twelve rejected inputs. The ten new draws returned on the same frame and scanline. Some rejected draws cost up to one extra scanline. Other battles and physical hardware remain open.</p>
<nav><a href="results.json">Measurements</a><a href="../../../docs/jasmine.md">Verification notes</a></nav></main></html>''')
    return ''.join(html)


def publish_review(root=ROOT):
    data=verify(root,export=True)
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text(gallery(data,root))
    return data
