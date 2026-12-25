"""Identify the reward call that affects movement after Quality and Supreme Balm."""
from concurrent.futures import ThreadPoolExecutor
from . import tarragon as t, forest_outcome as checks, saffron_forest as forest
from .remaster import check

r=t.r
ROOT=t.ROOT/'forest-diagnosis'
CALLS={'drop':(0x2cee6,4),'hp':(0x2cd9b,3),'formation':(0x20c23,4)}
CASES={1:(15939,15449),2:(15543,15881)}


def images():
    base,trial=t.parent.read(),t.read()
    old=t.parent.gate.yew
    result={key:t.read(key) for key in ('story','silent')}
    for name,(pos,size) in CALLS.items():
        result[name]=old.join(trial,trial,[(pos,base[pos:pos+size])])
    return result


def record(root):
    data=images()
    def run(pair):
        label,i=pair
        checks.forest.capture(root,label,data[label],i,follow=True)
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,[(label,i)for label in data for i in CASES]))


def verify(root=ROOT):
    """Record the failed controls. Never use later movement here as a release target."""
    data=images()
    f=checks.forest
    result={}
    for i,(old,new)in CASES.items():
        folders=[v.FINAL/'forest'/str(i) for v in (t.parent,t)]
        before,after=[checks.record(d,v.SHA,i)for d,v in zip(folders,(t.parent,t))]
        for label,image in data.items():
            path=root/label/str(i)
            check((path/'image.sha256').read_text().strip()==r.sha(image),'Wrong isolated trial')
            forest.paired_files(folders[int(label not in ('story','drop'))],path)
        spent,cleared,end=f.EVENTS[i]
        check([checks.next_battle(buf,end)['transition']for buf in (before,after)]==[old,new],
              'Unexpected second encounter')
        stop=min(old,new)
        for tick in range(f.FIRST,stop):
            a,b=(f.sample(buf,tick,0,f.SIZE)for buf in (before,after))
            if i==2 and tick==13690:
                # One byte during field graphics loading after the victory has cleared.
                check(cleared<tick<end and a[0x9d6]==30 and b[0x9d6]==255 and
                      a[:0x9d6]+a[0x9d7:]==b[:0x9d6]+b[0x9d7:],'Different field transfer')
            else:
                check(a==b,'Different party, event or combat state at '+str(tick))
        for label in ('action','victory','field','party','gear','bag'):
            check(len({(d/(label+'.png')).read_bytes()for d in folders})==1,'Different '+label)
        result[i]=dict(item=f.item_attack.p.records(r.rom_bytes())[i]['name'],spent=spent,cleared=cleared,
                       field=end,before=old,trial=new,delta=new-old)
    return result


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    report=verify(root)
    page=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Forest timing study</title>
<style>{STYLE}</style><main><small>JULIAN / ASSISTED ITEM SLOTS / SNES9X</small>
<h1>After the first victory</h1>
<p>The extra check for a Cudgel also runs on other reward messages. Restoring that one call reproduces the earlier run in every recorded file. Restoring the new HP or formation call alone leaves the change in place. The pub edits alone also reproduce the earlier run.</p>
<p>Both runs use the same buttons and the same item setup. The party, inventory, random cursor and event match up to the earlier second encounter. A single byte differs for one frame as the field loads after Supreme Balm. We kept both recordings to check the correction.</p>"""]
    for i,row in report.items():
        earlier=row['delta']<0
        page.append(f"""<h2>{row['item']}</h2><p>The next encounter starts {abs(row['delta'])/60:.2f} seconds {'earlier' if earlier else 'later'} at tick {row['trial']:,}, compared with {row['before']:,}.</p>""")
        for shot in ('victory','gear','back','later'):
            page.append('<section>')
            for v,title in ((t.parent,'Rosemary'),(t,'Tarragon trial')):
                page.append(pic(root,v.FINAL/'forest'/str(i)/(shot+'.png'),title+' · '+shot))
            page.append('</section>')
    (root/'index.html').write_text(''.join(page)+'</main></html>')
    return report


if __name__=='__main__':
    print(gallery())
