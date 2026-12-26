"""Opening company titles for the 14 settings selected by C4:BDD0."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import re
import sqlite3
from . import teak_names as proof
from .remaster import check

u,v,t=proof.u,proof.v,proof.t
n,r,h=u.n,u.r,u.h
ROOT=v.t.ROOT/'suffix'
JAPANESE=('','社','カンパニー','商会','グループ','コンツェルン','屋','貿易','隊','団','産業','商事','商店','物産')
LABELS=('','Co.','Company','Trading','Group','Conglomerate','Shop','Trade','Corps','Team','Industries','Enterprises','Store','Products')


def title(name,i):
    return name+(' '+LABELS[i]if i else '')


def build(cart):
    a=u.build(cart)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select decoded from descriptions where section='business' and slot between 173 and 186 order by slot")
        check(tuple(k[0]for k in rows)==JAPANESE,'New company choices')
    check(a[0x4bdf5:0x4be02]==h('a5201ac90e009003a900008520'),'Different count')
    check(a[0x4be11:0x4be1c]==h('ad94fa29f0ff05208d94fa'),'Changed suffix write')
    check(a[0x6cbb00:0x6cbd00]==r.rom_bytes()[0x2cbb00:0x2cbd00],'Occupied suffix storage')
    for image in (cart,r.rom_bytes()):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6c))',image,re.S):
            check(not 0x6cbaf8<=int.from_bytes(m[1],'little')<0x6cbd08,'Potential title reference')
    table=bytearray(16*14)
    for i in range(14):
        label=title('',i)
        check(len(label)<16 and v.batch.width(title('W'*8,i))<=160,'Company overflow')
        table[16*i:16*i+len(label)]=bytes(0x6e if c=='.'else n.CODES[c]for c in label[::-1])
    dot=bytearray(16)
    ink,width=v.latin.letter('.',v.batch.FONT)
    for x,y in ink:dot[y]|=128>>x
    code=n.assemble('teak_president',defines=['COMPANY','SUFFIX'])
    check(len(code)<=512 and len(t.CHARS)==56,'Overflow')
    return v.yew.join(a,a,[(0x6caf6e,bytes([56])),(0x6cb480,bytes(dot)),(0x6cb56e,bytes([width])),
                           (0x6cb900,code),(0x6cbc00,bytes(table))])


def record(folder,cart):
    def one(pair):
        name,i=pair
        text=(r.TEST/'business.lua').read_text()
        seed=n.encode(name)if name=='WWWWWWWW'else None
        extra='    write(0xfa94,read(0xfa94)-read(0xfa94)%16+'+str(i)+')\n'
        if seed:
            extra+=''.join(f'    write({0xf300+j},{code})\n'for j,code in enumerate(seed))
        text=text.replace('local pending', 'local seeded=false\nhook(0xc47d90,function()\n    if seeded then return end\n    seeded=true\n'+extra+'end)\nlocal pending')
        text=text.replace('    entry("screen", name)','    entry("suffix",tostring(read(0xfa94)%16))\n    entry("screen", name)')
        text=text.replace('if name == "raised" then','if name == "board" then')
        path=folder/name/f'{i:02d}'
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.with_suffix('.lua').open('x')as out:out.write(text)
        v.t.capture(path,cart,script=path.with_suffix('.lua').resolve())
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(one,[(name,i)for i in range(14)for name in ('Julian','WWWWWWWW')]))


if __name__=='__main__':
    a=build(u.parent.read())
    print(r.sha(a),flush=True)
    record(ROOT/r.sha(a)[:8]/'selected',a)


def routes(root,base,trial):
    from . import teak_run
    for loop in (True,False):
        tmp=teak_run.script(root,loop,True)
        with ThreadPoolExecutor(2)as pool:
            def side(en):
                cart=trial if en else base
                folder=tmp.parent/('after'if en else'before')
                v.t.capture(folder,cart,script=tmp.resolve())
            list(pool.map(side,(False,True)))


def study(root,base,trial):
    routes(root,base,trial)
    proof.record(root/'names',trial)


def verify(folder,base,cart):
    from PIL import Image
    from . import teak_check
    info=proof.verify(folder/'names',folder/'bid',cart,base,build=build)
    digest=r.sha(cart)
    def opening(path,*,prompt=True):
        image=Image.open(path/'board.png').convert('RGB')
        check((path/'sha256.txt').read_text()==digest or path==folder/'bid/before','Mixed images')
        for box in ((1,24,192,68),(40,219,200,254)):
            image.paste(0,box)
        if prompt:
            image.paste(0,proof.TITLES[1])
        return image.tobytes()
    ref=opening(folder/'bid/before')
    for name in ('Julian','WWWWWWWW'):
        for i in range(14):
            path=folder/'selected'/name/f'{i:02d}'
            rows=r.read_trace(path)
            check(rows[-4:]==[(1200,'suffix',str(i)),*r.read_trace(folder/'names/julian')[-3:]],
                  'Changed company type or state')
            check(opening(path)==ref,'Leaked company pixels '+str(i))
            proof.check_name(path/'board.png',name,label=title(name,i))
    for key,_,_ in proof.variants():
        check(opening(folder/'names'/key)==ref,'Different pixels outside name rows')
    paths=[folder/'loop'/side for side in ('before','after')]
    for path,image in zip(paths,(base,cart)):
        check((path/'sha256.txt').read_text()==r.sha(image),'Wrong loop ROM')
    previous,current=map(r.read_trace,paths)
    check(len(previous)==73 and len(current)==67 and current==[
        line for line in previous if not(line[1]=='render'and line[2].startswith(('message 175 ','message 293 ')))],
        'Different return timing')
    for key in (*teak_check.LOOP,'sub'):
        a,b=[Image.open(path/(key+'.png')).convert('RGB')for path in paths]
        if key!='sub':
            proof.check_name(paths[1]/(key+'.png'),'Julian')
            check(b.crop(teak_check.BOX).tobytes()==teak_check.expected(teak_check.LOOP[key]).tobytes(),
                  'Changed selection '+key)
        for im in (a,b):
            im.paste(0,(1,24,192,68))
            im.paste(0,(40,219,200,254))
            if key!='sub':
                im.paste(0,proof.TITLES[1])
        check(a.tobytes()==b.tobytes(),'Outside title bounds '+key)
    return dict(info,settings=14,combinations=28,loop=len(current))


def render(folder,data):
    from html import escape
    from .fennel_preview import header,pic
    out=[header('The president and the company','PRIVATE PLAYTEST').replace('FENNEL','TEAK'),'''
<nav><a href="#names">Player names</a><a href="#titles">Company types</a><a href="#bid">Acquisition</a></nav>
<aside>These Mesen replays start Julian’s business event in Pidona with assisted progress. The company headings and president’s question are in English. The account labels, negotiation and company setup are separate work.</aside>
<h2>Opening menu</h2><section>''']
    for tag,caption in [('before','Before'),('after','After')]:
        out.append(pic(folder,folder/'bid'/tag/'board.png',caption))
    out.append('''</section><h2 id="names">Nineteen name tests</h2>
<p>The eight default names leave five pixels between words. For very wide custom names the question narrows word gaps in one-pixel steps to fit. The heading always keeps five. Each test substitutes only the name bytes, so the portrait is still Julian.</p><section>''')
    for key,name,_ in proof.variants():
        kind='Default' if key.startswith('stock')else 'Typed' if key!='julian'else 'Original'
        out.append(pic(folder,folder/'names'/key/'board.png',f"{kind} · {name} · {data['gaps'][key]} px"))
    out.append('''</section><h2 id="titles">Fourteen company settings</h2>
<p>The tests set the saved company type immediately before the first title draw. The wording below is provisional. The SFC supplies separate endings, and the local Steam data has no matching list of all fourteen. The longest titles begin at column 17 to leave the blank background tile intact.</p>''')
    for i,(ja,en)in enumerate(zip(JAPANESE,LABELS)):
        out.append(f'<h3>{i} · {escape(ja or "∅")} · {escape(en or "Name only")}</h3><section>')
        for name in ('Julian','WWWWWWWW'):
            out.append(pic(folder,folder/'selected'/name/f'{i:02d}/board.png',title(name,i)))
        out.append('</section>')
    out.append('''<h2 id="bid">The first contribution</h2><p>The cursor wraps in both directions and returns to the third option after canceling. The rival bids 141,688. Hans Trading contributes 83,076 and capital remains 100,000.</p>''')
    for key,caption in [('buy','Buy Business'),('winery','First property'),('raised','Contribution')]:
        out.append('<section>')
        for tag,label in [('before','Before'),('after','After')]:
            out.append(pic(folder,folder/'bid'/tag/(key+'.png'),label+' · '+caption))
        out.append('</section>')
    return ''.join(out)+'</main></html>'
