"""Keep the Dogwood forest discrepancies reproducible independently of the palace."""
from . import dogwood as g,forest_outcome as f,ash_exit_report as labels
from .remaster import check

S=f.S
MAP=f.MAP
game=f.forest
AFFECTED={0:(14324,0x228a,0x1922,0x0041,14491),
          6:(13515,0x20a2,0x1c21,0xffff,13652)}


def diagnostic(index,root=g.ROOT):
    earlier=g.previous.ROOT/'forest'/str(index)
    latest=root/'forest'/str(index)
    a=f.record(earlier,g.previous.SHA,index)
    b=f.record(latest,g.SHA,index)
    name=labels.NAMES[index]
    end=game.EVENTS[index][2]
    pictures=[p for p in game.frames(index,True,None).values()
              if (earlier/(p+'.png')).read_bytes()!=(latest/(p+'.png')).read_bytes()]
    if index not in AFFECTED:
        check(a==b and not pictures,'Unexpected change for '+name)
        return dict(item=name,equal=True,frames=len(a)//S)
    check(a==f.record(root/'no-panels'/str(index),g.chapter.SHA,index),
          'Palace text affected the forest')
    frame,address,left,right,field=AFFECTED[index]
    check(pictures==((['field']if index==6 else [])+['back','roaming','later']),
          'Different screenshot changes for '+name)
    k=(frame-game.FIRST)*S+0x500+address-0x2000
    stop=(field-game.FIRST)*S
    check(a[:k]==b[:k] and a[k+2:stop]==b[k+2:stop] and
          (a[k:k+2],b[k:k+2])==(left.to_bytes(2,'little'),right.to_bytes(2,'little')),
          'Unexpected first difference for '+name)
    old,new=[f.next_battle(data,end)for data in (a,b)]
    cutoff=min(old['transition'],new['transition'])
    # The first unexpected word above is deliberately still a failure in
    # the ordinary verifier. Check which state remains equal independently.
    for j in range(0,len(a),S):
        x,y=a[j:j+S],b[j:j+S]
        t=game.FIRST+j//S
        check(x[:0x30a]==y[:0x30a] and x[0x30e:0x500]==y[0x30e:0x500],'Party, flags or bag changed')
        if t<cutoff:
            check(x[0x30a:0x30e]==y[0x30a:0x30e] and x[0xa80:MAP]==y[0xa80:MAP],
                  'Clock, command, RNG, event or location changed before contact')
            if t!=frame:
                check(x[0x500:0xa80]==y[0x500:0xa80],'Additional combat difference')
    check(game.sample(a,field,MAP,4096)!=game.sample(b,field,MAP,4096),'Unrecognized field difference')
    return dict(item=name,equal=False,frames=len(a)//S,word=hex(address),sample=frame,
                resume=end,field=field,control=old,trial=new,pictures=pictures)


def gallery(root=g.ROOT):
    """Link original screenshots and distinguish exact replays from later contacts."""
    import json
    import os
    from html import escape
    rows=[diagnostic(i,root)for i in range(8)]
    comparisons=g.exits(root/'exits')
    restored=g.recheck_exits()
    dest=root/'exits'
    def frame(p,label):
        check(p.is_file(),'Missing screenshot')
        url=escape(os.path.relpath(p,dest),quote=True)
        return f'<figure><figcaption>{label}</figcaption><a href="{url}"><img src="{url}" alt="{label}"></a></figure>'
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dogwood · Returning from battle</title>
<style>
:root{color-scheme:dark}body{max-width:1080px;margin:auto;padding:3vw;font:17px/1.55 system-ui;background:#0d2026;color:#f2ede3}
h1,h2,b,th{color:#ffda9b}h1{font:clamp(2rem,6vw,4rem) Georgia}h2{margin-top:2em;border-top:1px solid #576e70;padding-top:1em}
a,small{color:#a0dfd3}p{max-width:77ch}table{border-collapse:collapse;text-align:left;width:100%}td,th{padding:.4em;border-bottom:1px solid #445859}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:1em}figure{margin:0}
img{width:100%;image-rendering:pixelated}figcaption{padding:.6em 0}
.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin:1em auto}
button{background:#4d5a62;border:2px solid transparent;color:white;border-radius:3px;padding:.6em 0;font:inherit;font-size:clamp(.66rem,2.7vw,1rem)}
button:hover,button:focus{border-color:white;cursor:pointer}
.earlier{background:#2e6875}.later{background:#965226}.same{background:#407350}
output{display:block;min-height:3em;color:#afe4d9}
</style>
<small>PRIVATE TEST &nbsp; / &nbsp; SINON FOREST &nbsp; / &nbsp; 04c3d7f7</small>
<h1>Returning from battle</h1>
<p>Six of the eight item recordings match Chestnut exactly. Two differ for a single 16-bit word on one frame after victory, then agree again through the return to the map. Both preserve the original party, inventory, coordinates and return frame. The next fight varies.</p>
<p>The same palace text with the three additional action panels removed matches Chestnut on both affected recordings. The ordinary first-fight comparison still rejects this trial.</p>
<p><b>Update · 71da7c38</b> The revised enemy labels finish at the original clock positions. All 240 follow-up recordings match Chestnut, including the party, inventory, random state and encounter timing. The charts show the earlier version so the problem stays reproducible. A separate Faerie Stone replay is still under investigation.</p>
<nav><a href="../actions/index.html">Three action panels</a> · <a href="../palace/index.html">Palace dialogue</a> · <a href="results.json">Raw measurements</a></nav>
<h2>Moving the two menu exits</h2>
<p>Each test starts from an identical menu checkpoint on its own cartridge. Rows move the first B press in seven-frame steps. Columns add eleven frames between the presses. Select a cell for the elapsed time from the second press to the next encounter. Each observation lasts up to 1,491 frames.</p>
<p>Blue cells show earlier encounters and amber cells show later encounters. Green means the same frame. Gray means neither run reached another fight. A single arrow marks a contact observed in only one run.</p>''']
    for i,v in comparisons.items():
        row=rows[i]
        a=g.previous.ROOT/'forest'/str(i)
        z=root/'forest'/str(i)
        counts=v['summary']
        latest=restored[i]
        check(latest['same']==counts['before'] and latest['same']+latest['neither']==120,
              'Unconfirmed encounter correction')
        html.append(f'''<h2>{row["item"]}</h2>
<p>The word at {row["word"]} differed at frame {row["sample"]:,}. Both recordings returned at {row["resume"]:,}. Field animation or enemy movement first differed at {row["field"]:,}.</p>
<p><b>{counts["earlier"]} earlier</b> · {counts["later"]} later · {counts["same"]} same · {counts["neither"]} outside both windows. A contact was recorded in {counts["before"]} Chestnut runs and {counts["after"]} Dogwood runs.</p>
<p>After the fix, {latest["same"]} contacts occurred at exactly the same time. Both recordings stayed clear for the remaining {latest["neither"]} tests.</p>
<div class="grid">''')
        for k,(before,after) in enumerate(v['pairs']):
            old,new=[1491 if n is None else n for n in (before,after)]
            kind='earlier' if new<old else 'later' if old<new else 'same' if before is not None else 'none'
            delta='·' if kind=='none' else '←' if before is None else '→' if after is None else f'{new-old:+d}'
            label=f'Row {k//10+1}, column {k%10+1}. Chestnut {before if before is not None else "outside window"}. Dogwood {after if after is not None else "outside window"}.'
            html.append(f'<button class="{kind}" aria-label="{label}">{delta}</button>')
        html.append('</div><output aria-live="polite"></output>')
        for file,label in (('victory','First battle result'),('field','Return to the field'),('later','End of observation')):
            html.append('<h3>'+label+'</h3><section>'+frame(a/(file+'.png'),'Chestnut')+
                        frame(z/(file+'.png'),'Dogwood trial')+'</section>')
    html.append('''<script>
for (const grid of document.querySelectorAll('.grid')) {
 const show=b=>grid.nextElementSibling.textContent=b.getAttribute('aria-label')
 for(const cell of grid.children)for(const event of ['focus','click','mouseover'])cell.addEventListener(event,()=>show(cell))
 show(grid.firstElementChild)
}
</script></html>''')
    (dest/'index.html').write_text('\n'.join(html))
    (dest/'results.json').write_text(json.dumps(dict(sha256=g.SHA,items=rows,schedules=comparisons,
                    correction=dict(sha256=g.TIMED,results=restored)),indent=2)+'\n')
    return {i:v['summary']for i,v in comparisons.items()}
