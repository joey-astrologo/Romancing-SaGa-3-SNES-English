"""Rebuild the Pidona choices and check every colored pixel in Mesen."""
import json
import sqlite3
from contextlib import closing
from PIL import Image,ImageChops
from . import teak_run as u
from .remaster import check
from .fennel_preview import header,pic

v,r,root=u.v,u.r,u.ROOT
SHA='8c0da3209a565f224cd1834e449b7f68b6e04349bc89620ea7849556fc4de387'
LOOP={'board':0,'left':2,'right':0,'buy':1,'partners':2,'back':2,'again':1,'raised':0}
RED=(198,0,0)
BOX=(125,126,386,158)


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        u.business.verify_db(db)
        rows=db.execute("select en from strings where category='system' and id between 960 and 962 order by id")
        check([x[0]for x in rows]==[x[-1]for x in v.MENU],'Changed Steam choices')


def expected(selection):
    im=Image.new('RGB',(512,448),'white')
    for i,(slot,offset)in enumerate(zip(v.MENU,v.OFFSETS)):
        x=slot[2]+offset-128
        for dx,dy in v.latin.compose(slot[-1],v.batch.FONT)[0]:
            for row in [126,127]:
                im.putpixel((x+dx,row+2*dy),RED if i==selection else (0,0,0))
    return im.crop(BOX)


def verify(folder,control,trial):
    source()
    check(v.build(control)==trial,'Unexpected business trial')
    counts=[]
    for name in ('bid','loop'):
        sides=[folder/name/side for side in ('base','trial')]
        logs=[]
        for side,cart in zip(sides,(control,trial)):
            check((side/'sha256.txt').read_text()==r.sha(cart),'Wrong recording')
            rows=r.read_trace(side)
            check([int(value)for _,kind,value in rows if kind=='bold']==
                  ([13,14,15]*(2 if name=='bid'else 3)if side==sides[1]else []),'Wrong redraws')
            logs.append(list(u.normalize(rows)))
            if name=='bid':
                u.business.verify(logs[-1],cart,'japanese')
        check(logs[0]==logs[1],'Different renders, ticks or state')
        counts.append(len(logs[0]))
        labels=LOOP if name=='loop'else {'board':0,'buy':1}
        names=[value for _,kind,value in logs[0] if kind=='screen']
        check(set(names)==(set(LOOP)|{'sub'} if name=='loop'else set(u.business.SHOTS.values())),'Screens')
        for shot in names:
            a,b=[Image.open(path/(shot+'.png')).convert('RGB')for path in sides]
            if shot in labels:
                check(b.crop(BOX).tobytes()==expected(labels[shot]).tobytes(),'Incorrect Bold choice '+shot)
                a.paste(0,BOX)
                b.paste(0,BOX)
            elif name=='bid':
                for im in (a,b):
                    u.business.mask(im,shot)
            check(ImageChops.difference(a,b).getbbox()is None,'Unexpected picture change '+shot)
    return dict(control=r.sha(control),trial=r.sha(trial),rows=counts)


def render(folder,root=root):
    out=[header('Pidona business menu','PRIVATE TRIAL').replace('FENNEL','TEAK'),'''<aside>These are Mesen captures from an assisted start in Pidona. Only the three choices have changed. The Japanese prompt, account totals and later screens are still in progress.</aside>
<p>Steam’s full wording fits in the existing panel. The left choice gives one 16-pixel tile to the right choice. Each label sits in the middle of its own red selection area. The cursor wraps both ways and remembers the last option on return.</p>''']
    for route,key,title in [('bid','board','See Info'),('bid','buy','Buy Business'),('loop','left','Left wraps to Partners &amp; More'),('loop','right','Right wraps to See Info'),('loop','sub','Open the partner menu'),('loop','back','Cancel and restore the third option'),('bid','raised','Confirm Hans Trading')]:
        out.append(f'<h2>{title}</h2><section>')
        for side,caption in [('base','Before'),('trial','After')]:
            out.append(pic(root,folder/route/side/(key+'.png'),caption))
        out.append('</section>')
    out.append('''<p>Capital remains 100,000. The first contribution is 83,076 against 141,688. The striped background can change colors even between two control replays. This check compares the stable bidding panels and the amounts in memory.</p></main></html>''')
    return ''.join(out)


if __name__=='__main__':
    a=v.base.read()
    folder=root/'local'
    report=verify(folder,a,v.build(a))
    check(report['trial']==SHA,'Trial image changed')
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(render(folder))
