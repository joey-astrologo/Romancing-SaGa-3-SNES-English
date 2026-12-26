"""Check the two callers, all routes and both answers to Sarah."""
import json
from PIL import ImageChops
from . import carob_run as run,cumin_travel_check as previous
from .fennel_preview import STYLE,pic
from .remaster import check

c,v=run.c,previous.v
ROOT=c.ROOT/'paired'
SHA='d94bc124c5b752dbebaab00ee6cd636d2b2730f5f72f0699a5398472d74c5c3e'


def selectors(info,old,baseline,root,digest,native,count):
    for folder,sha in ((old,baseline),(root,digest)):
        for sub in ('selector','markers53'):
            check((folder/sub/'sha256.txt').read_text().strip()==sha,'Wrong selector cartridge')
    rows=(old/'selector/lookups.tsv').read_text().splitlines()
    for k,(lo,hi)in info['events'].items():
        a,b=native[k]
        check(0<=a<b<=0x400000 and a>>16==(b-1)>>16,'Invalid native script bank')
        check(rows[k]==f'{k:03X}\t{0xc0+(a>>16):02X}\t{a&65535:04X}\t{b&65535:04X}\t1','Wrong original script')
        rows[k]=f'{k:03X}\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(rows)==3072 and rows==(root/'selector/lookups.tsv').read_text().splitlines(),'Unexpected event change')
    mask=bytearray((old/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        i=pc-0x530000+1
        check(mask[i]==48,'Existing mark overwritten')
        mask[i]=49
    check(len(info['marks'])==count and len(mask)==229379 and mask==(root/'markers53/routes.bin').read_bytes(),
          'Changed marker lookup')


def routing(info):
    selectors(info,previous.ROOT,previous.SHA,ROOT,SHA,c.NATIVE,51)
    incoming=[(int(x['id'],16),op,args[0])for x in previous.event_rebuild.extract(c.r.rom_bytes(),extended=True)
              for op,args,_ in x.get('ops',[])if op in (-1,-2)and args in ([0x483],[0x493])]
    check(incoming==[(0x478,-2,0x493),(0x482,-1,0x483),(0x483,-2,0x493)],'New callers')


def lettering(im,left,top,lines,selected=None,extra=()):
    white=(255,255,255)
    reds={(255,105,106),(255,80,82),(255,16,16),(255,8,8),*extra}
    width=128 if left==32 else 144
    got={(i%width,i//width):p in reds for i,p in enumerate(im.crop((left,top,left+width,top+48)).getdata())if p in reds or p==white}
    want={(x,y+16*i):i==selected for i,line in enumerate(lines)
          for x,y in previous.latin.compose(line,c.a.batch.FONT)[0]}
    check(got==want,'Different ink '+str(lines)+' '+str(list(got.items()^want.items())[:5]))


def pictures(a,b,shots,key,name,gap,choice,caller):
    plan=c.LINES[50701]if key==0x493 else c.t.LINES[key][0]
    question=(('Julian'if name=='stock'else name)+',',*c.LINES[49976][1:])
    count=0
    for page in shots.values():
        left,right=[v.pixels(p/(page+'.png'))for p in (a,b)]
        diff=ImageChops.difference(left,right)
        if page=='end':
            check(not diff.getbbox(),'Different final view')
            continue
        j=int(page[4:])
        if caller==0x482:
            lettering(right,32,39,question if j<3 else c.LINES[49998])
            count+=1
            diff.paste((0,0,0),(32,39,176,87))
            if j==1:
                lettering(right,64,135,plan)
                count+=1
            if j==2:
                lettering(right,64,135,(plan[-1],*c.LINES[49986],*c.LINES[49990]),1+choice)
                count+=1
            if j in (1,2):
                diff.paste((0,0,0),(64,135,208,183))
        elif key==0x493 and j in (8,9):
            if j==8:
                lettering(right,64,135,plan)
                count+=1
            else:
                def menu(im):
                    # The red selection pulses. Only normalize the selected ink.
                    colors=list(im.crop((64,151,208,183)).getdata())
                    ink=[i for i,(r,g,b)in enumerate(colors)if r==255 and g<=160 and abs(g-b)<=3]
                    check(len(ink)==(121 if choice else 239)and all(i//2304==choice for i in ink),'Ellen selection')
                    for i in ink:
                        colors[i]=(255,0,0)
                    return colors
                check(menu(left)==menu(right),'Changed Ellen choices')
            diff.paste((0,0,0),(64,135,208,183))
        if diff.getbbox() and key==0x493:
            changed=[(i%256,i//256)for i,x in enumerate(diff.getdata())if x!=(0,0,0)]
            expected=4 if caller==0x477 and gap==150 and choice and j==9 else 46 if gap==225 and j==3 else 45
            if len(changed)==expected and all(y<23 and (56<=x<64 or 170<=x<182)for x,y in changed):
                continue
        check(not diff.getbbox(),'Changed background '+page+' '+str(diff.getbbox())+' '+str(b))
    return count


def pair(key,name,gap,choice,caller):
    data=[]
    for side,sha in (('control',c.mint.SHA),('trial',SHA)):
        path=ROOT/side/run.rel(key,name,gap,choice,caller)
        steps,shots,down=run.plan(key,gap,choice,caller,side=='trial')
        rows=previous.trace(path,sha,shots,steps,down)
        data.append((path,rows))
    (a,old),(b,new)=data
    check(all(x[:5]+x[7:8]+x[10:12]+x[13:14]==y[:5]+y[7:8]+y[10:12]+y[13:14]for x,y in zip(old,new)),
          'Changed party, location, event, random cursor or control frame '+str(b))
    mi=run.calls.menu(caller,0)-1
    check([i for i,(x,y)in enumerate(zip(old,new),v.TURN)if x[14]!=y[14]]==
          (list(range(steps[mi-1]-1,steps[mi-1]+2))if key==0x493 else []),'Unexpected input difference')
    flags=bytearray(run.flags(key))
    for n in (79463,79474,*steps,max(shots)):
        after=(b/f'w{n}.bin').read_bytes()
        if key!=0x493 or n!=steps[mi-1]:
            check(after==(a/f'w{n}.bin').read_bytes(),'Changed party snapshot')
        check(len(after)==1280 and c.r.sha(after)==new[n-v.TURN-1][11],'Wrong RAM sample')
        if n>=79474:
            check(after[0]==after[0x4be]==0 and after[0x300:0x308]==run.encoded(name),'Different player')
        if n==79474:
            check(after[0x482:0x485]==flags,'Wrong initial state')
    if not choice:
        if caller==0x482:
            flags[1]|=0xa0
        else:
            flags[0]=0xca
    check(after[0x482:0x485]==flags,'Changed choice outcome '+str(b))
    planpc={0x493:'53E295',0x490:'53E0C1',0x492:'53E1B8'}[key]
    pc={mi-1:planpc}
    if caller==0x482:
        pc.update({0:'53E360',2:'53E38E',3:'53E3C2'})
        check(new[7][5]==('53E306'if name=='stock'else '53E314'),'Wrong name path')
    for j,step in enumerate(steps):
        if j in pc:
            i=step-v.TURN
            check(new[i-35][5]==new[i][5]==pc[j]and new[i+1][5]!=pc[j],'Missed wait '+str((j,new[i][5],b)))
    windows=pictures(a,b,shots,key,name,gap,choice,caller)
    return dict(caller=f'{caller:X}',key=f'{key:X}',name=name,gap=gap,choice=choice,frames=len(new),
                end=next(int(x[0])for x in new if int(x[0])>79466 and x[7]=='0'),pictures=2*len(shots),windows=windows)


def verify():
    base=c.parent()
    check(c.r.sha(c.build(base))==SHA==c.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Carob')
    routing(c.event(base))
    cases=[pair(*case)for case in run.cases()]
    return dict(parent=c.mint.SHA,sha256=SHA,cases=cases,records=list(c.LINES),
                **{k:sum(row[k]for row in cases)for k in ('frames','pictures','windows')})


def gallery(data):
    check(len(data['cases'])==120 and data['sha256']==SHA,'Incomplete comparisons')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Carob · Julian and Sarah</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / CAROB / PRIVATE EMULATOR TRIAL</small>
<h1>Julian visits Sarah</h1>
<nav><a href="#menu">Choices</a><a href="#names">Names</a><a href="#plans">Travel plans</a>
<a href="#ellen">Ellen</a><a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Five more Steam entries bring the trial to 500 across 174 scripts. These assisted visits start at the same Loanne table with temporary party and story settings.</p>
<aside>120 paired visits · {data['frames']:,} frames per build · {data['pictures']:,} screenshots
<br>Both builds agree on the final scene, party and return to play in every pair.</aside>''']
    def show(side,n,label,key=0x493,name='stock',choice=0,caller=0x482):
        return pic(ROOT,ROOT/side/run.rel(key,name,150,choice,caller)/f'page{n}.png',label)
    def compare(n,label,**kwargs):
        body.extend(['<section>',show('control',n,'Mint · '+label,**kwargs),show('trial',n,'Carob · '+label,**kwargs),'</section>'])
    body.append('<h2>Sarah’s question</h2>')
    compare(0,'Default name')
    body.append('''<h2 id="menu">When Julian has no plans</h2>
<p>The original menu opens as soon as Julian finishes speaking. Steam gives him a pause. Carob uses that pause so the player can read the whole reply before making a choice. The two other travel plans already pause here.</p>''')
    compare(1,'Before advancing')
    compare(2,'Invite Sarah')
    compare(3,'Sarah agrees')
    compare(2,'Say goodbye',choice=1)
    body.append('<p>The highlight pulses at a different point in its cycle. The red letters always follow the selected choice. A few pixels in the animated flames also differ during the fallback exchange.</p>')
    body.append('<h2 id="names">The same comma after each name</h2><section>')
    for name in ('stock','Julian','JulianA','WWWWWWWW','I','W','Li','WW','Luna'):
        body.append(show('trial',0,'Default Julian'if name=='stock'else 'Typed '+name,name=name))
    body.append('</section><h2 id="plans">Two other travel plans</h2>')
    for key,label in ((0x490,'Pidona with Tom'),(0x492,'North with Khalid')):
        body.extend(['<section>',show('trial',1,label,key),show('trial',2,'Invite Sarah',key),'</section>'])
    body.append('''<h2 id="ellen">A second caller</h2>
<p>Julian gives Ellen the same reply. Her surrounding questions and choices are still Japanese. We checked both outcomes here too.</p>''')
    compare(8,'Julian’s reply',caller=0x477)
    compare(9,'Return to Ellen’s menu',caller=0x477)
    body.append('</main></html>')
    return ''.join(body)


def report():
    data=verify()
    page=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)
    return {k:v for k,v in data.items()if k!='cases'}


if __name__=='__main__':
    print(report())
