"""Identify the last 27 frames of the C3 menu replay in context."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import sorrel as v,chestnut_spells as m
from .remaster import check

r=v.r
ROOT=v.ROOT/'spell-c3'
CASE='list/c3'


def images():
    return dict(parent=v.c.read(),no_growth=v.read('no_growth'),quiet=v.read('quiet'),trial=v.read())


def record():
    def run(item):
        name,image=item
        base=ROOT/name
        base.mkdir(parents=True)
        shutil.copyfile(m.REFERENCE/'start.mss',base/'start.mss')
        script=(r.TEST/dict(m.jobs())[CASE]).read_text()
        pos=script.index('local route=')
        hooks="""local growth=assert(io.open(dir.."growth.tsv","w"))
for _,pc in ipairs({0xc2cdd7,0xc2ce34,0x61e2e8,0x61e509,0xc0ff0d,0xd8db70,0xc2e09c})do
    hook(pc,function()
        if t<11950 then return end
        local s=emu.getState()
        local dp=s["cpu.d"]
        growth:write(string.format("%d %06X %04X %04X %04X %04X %04X %02X %04X %s\\n",t,pc,dp,s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],r(dp+0x3d),w(dp+0x7a),s["masterClock"]))
        growth:flush()
    end)
end
"""
        path=base/'probe.lua'
        path.write_text(script[:pos]+hooks+script[pos:])
        m.titles.m.art.spell_menu.capture(base/CASE,image,script=path.resolve())
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,images().items()))


if __name__=='__main__':
    record()


def controls():
    import json
    baseline=v.c.FINAL/'spells'
    folder=v.FINAL/'spells'
    pins=('254190aeea058994caa7797ca89b10d3d8b4ec1e16f5227fc10884dd4c222dbf',
          'b0dbe0445371134b5940d389a3d415e3daaff80482faa76fab19ceee5785cd5d')
    def files(d):
        return {p.name for p in d.iterdir()if p.suffix in ('.tsv','.bin','.srm') and p.name!='growth.tsv'}
    fields=files(baseline/CASE)
    check({'light.tsv','frames.bin','layer.bin','spell.tsv','initial.srm'}<=fields,'Incomplete spell control')
    for tag,image in images().items():
        changed=tag in ('quiet','trial')
        expected=(folder if changed else baseline)/CASE
        sample=ROOT/tag/CASE
        m.w.captured(sample,r.sha(image))
        check((ROOT/tag/'start.mss').read_bytes()==(m.REFERENCE/'start.mss').read_bytes() and
              r.sha((sample/'growth.tsv').read_bytes())==pins[changed] and
              files(sample)==files(expected)==fields,'Unrecognized growth timing '+tag)
        m.w._match(expected,sample,sorted(fields))
    m.w._match(baseline/CASE,folder/CASE,sorted(fields-{'light.tsv'}))
    _,delta=m.blanking(baseline/CASE/'light.tsv',folder/CASE/'light.tsv')
    check(r.sha(json.dumps(delta).encode())=='57cad1bd8c6d36d9622530f28c2a34a46e689f98405c09decc06aa9559497f2c' and
          [frame for _,frame,_,_ in delta]==[n for n in range(11980,12007)for i in range(2)],'Different blanking interval')
    return dict(case=CASE,controls=4,writes=len(delta),max_clocks=max(abs(x-y)for _,_,x,y in delta))


def verify(gallery=False):
    from . import fennel_spells as old
    folder=v.FINAL/'spells'
    evidence=controls()
    previous=old.verify()
    initial,actual=map(old.prior.lights,(old.ROOT,folder))
    key=folder.relative_to(folder)/CASE/'light.tsv'
    check(initial.keys()==actual.keys() and len(initial)==80 and
          {k for k in initial if initial[k]!=actual[k]}=={key} and
          initial[key]==(v.c.FINAL/'spells'/key).read_bytes()and
          {p.parent.relative_to(folder).as_posix()for p in folder.rglob('sha256.txt')}=={k for k,_ in m.jobs()},
          'Unexpected brightness change')
    def match(base,new,names):
        ref=old.ROOT/new.relative_to(folder)
        m.w.captured(ref,old.f.SHA)
        m.w._match(ref,new,names)
    data=m.audit(folder,candidate=v.SHA,match=match)
    check(data['brightness']=='e63738e918e194cc9ef6c579a3e082716fb7099ce5fc72a0ab2b1ad998aa2bd2',
          'Different spell phases')
    for name in ('cases','extra'):
        check(len(data[name])==len(previous[name]),'Incomplete spell cases')
        for row,old_row in zip(data[name],previous[name]):
            if row['path']==CASE:
                row=dict(row,shifts=old_row['shifts'])
            check(row==old_row,'Changed spell result '+row['path'])
    if gallery:
        m.render(folder,data)
        path=folder/'index.html'
        html=path.read_text().replace('Chestnut','Sorrel').replace('CHESTNUT','SORREL')
        title='<h1>Spells in battle</h1>'
        check(html.count(title)==1,'Missing spell heading')
        path.write_text(html.replace(title,title+'<p>Compared with Chervil, 54 brightness writes in the Sparkling Mist menu test moved within the same blank scanlines after a battle. The figures below use Beech as the baseline.</p>'))
    return dict(spells=data['summary'],margins=old.prior.hemlock_preview.margins(data),blanking=evidence)
