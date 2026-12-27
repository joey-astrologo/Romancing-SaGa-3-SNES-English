"""Timed lines in the mass combat directory. Preserve the original wait and scroll commands."""
from . import army_beats as beats
from .remaster import check

base,w,r,t,src=beats.base,beats.w,beats.r,beats.t,beats.src
width=w.flow.width


def script(i):
    # Each group ends on the indicated native drawing step. Row coordinates
    # include the actual scroll in the SFC map. The last two fields specify
    # the horizontal pen and whether a three-pixel word space is needed.
    common=[(7,3,'Battle report!'),(15 if i==186 else 16,5,f'Surviving intruders: {186-i}')]
    if 181<=i<=185:
        return common
    return {
      21:[(14,3,'Info Leak effects|have worn off.')],
      62:[(6,3,'Battle report:',65),(22,3,'A cavalry|of 2000 has appeared|behind enemy lines!',65),
          (30,3,'The cavalry launches a|surprise attack!',65,True)],
      65:[(6,5,'A message is delivered!',65),(13,3,'No one is'),(18,5,'on the'),(30,7,"Goblin's side!"),(38,9,'- Radom',131)],
      66:[(8,3,'Front Chaaarge!')],
      69:[(7,3,'Blast it!'),(15,5,"You won't"),(21,7,'be so lucky'),(27,9,'next time!')],
      75:[(7,3,'Battle report!',59,True),(23,3,"The enemy's|trebuchet unit appears|to have recovered!",59,True),
          (32,5,'Activate trebuchets!',74)],
      96:[(6,3,'Battle report!'),(16,5,'The weather in Loanne'),(23,7,'is getting worse...')],
      180:[(9,3,'Good. Everything|is going as planned.',65,True),
           (15,3,'Battle report:',65,True),(33,3,'The enemy|intruders are being|intercepted at the castle',65,True),
           (47,3,'gate rooms. The castle|gate must be protected',65),
           (52,7,'against the enemy',65,True),(56,9,'until the intruders',65,True),
           (62,11,'have been eliminated.',65,True),(71,5,'Siege the castle!',84)],
      186:common+[(31,3,'The guard unit|succeeded in reclaiming|the castle gate room!',65),
                  (43,3,'Excellent! Fall back|inside the castle!')],
      187:[(24,3,'Wh-what!?|The battle is lost if|the castle gate is closed!',63,True),
           (31,9,'Our plan has failed...',63,True),(39,5,'All Retreat!',97)],
      236:[(6,3,'Grrr! Grrr!'),(12,5,'Grrr! Grrr!'),(19,3,'A horde of'),(27,5,'frenzied goblins'),(35,7,'is charging!')],
    }[i]


def positions(pc,data):
    count=0
    page=0
    for offset,cell in src.commands(data):
        op=cell[0]
        if op<0x24 or op>=0x50:
            yield pc+offset+len(cell),count%8==0,page
            count+=1
        if op in (0x24,0x2d,0x2f):
            count=0
        if op==0x2f:
            page+=1


def pulses(i,line,n):
    if line in ('Battle report!', 'Battle report:'):
        parts=['B','at','tle',' re','po','rt',line[-1]]
        if n==6:
            parts[-2:]=['rt'+line[-1]]
    elif i==65 and line=='- Radom':
        parts=['','','','-',' R','a','d','om']
    elif i==65 and line in ('No one is','on the',"Goblin's side!"):
        import re
        parts=re.findall(r' *[^ ]',line)
        if line.endswith('!'):
            parts[-2:]=['e!']
    else:
        return []
    check(len(parts)==n and ''.join(parts)==line,'Wrong speech beats '+line)
    return [''.join(parts[:j+1])for j in range(n)]


def reveal(parts,j,left,tight,short):
    # A sustained sound must leave complete letters on the screen. Redraw
    # the shared boundary tile so it retains every earlier letter.
    text=parts[j]
    if not text:
        return left//8,2,(set(),set())
    ink=w.lettering(text,left,tight)
    before=w.lettering(parts[j-1],left,tight)if j and parts[j-1]else set()
    spread=w.planar(ink-before)[1]
    start=min(x for x,y in spread)//8
    stop=max(x for x,y in spread)//8+1
    check(stop-start<=(2 if short else 3),f'Cue overflow {text}')
    n=max(2,stop-start)
    return min(start,25-n),n,w.planar(ink)


def plans(cart):
    rows=src.roster(cart)
    result={}
    for i,pc,data in src.directory(cart):
        if rows[i]['group']!='Speech and waits':
            continue
        cells=list(positions(pc,data))
        expected=' '.join(src.TAG.sub('',rows[i]['target'].replace('$24',' ').replace('$2d',' ').replace('$2f',' ').replace('$37',' ')).split())
        groups=script(i)
        actual=' '.join(k[2].replace('|',' ') for k in groups)
        check(expected==actual,f'Wording {i} {expected} / {actual}')
        start=used=0
        prev=-1
        records=[]
        frames=[]
        for end,y,text,*args in groups:
            lines=text.split('|')
            left=args[0] if args else 65
            tight=len(args)>1 and args[1]
            jobs=cells[start:end]
            page=jobs[0][2]
            check(len(jobs)==end-start and all(z==page for a,b,z in jobs),'Page')
            if page!=prev:
                used=0
                prev=page
            parts=[]
            for k,line in enumerate(lines):
                pen=left
                if k==0 and (i,end)in ((62,22),(75,23),(180,33)):
                    heading=frames[-1][0]
                    line=heading+' '+line
                    pen=left+width(heading)-1
                ink=w.lettering(line,left,tight)
                planes=w.planar(ink)
                first=(pen-1)//8
                stop=max(u for u,v in ink)//8+1
                check(first>=7 and stop<=25,f'Panel {i}: {line} {first}..{stop}')
                parts.append((line,y+2*k,first,stop-first,planes))
            sizes=[p[3] for p in parts]
            runs=[(u,short)for u,short,page in jobs]
            sections=w.chunks(sizes,runs)
            if (i,end)in ((62,30),(180,56),(180,9)):
                # The third column transfers can prefetch the first tile
                # of a four-column step using their spare DMA bytes.
                counts=[[2,3,4,3,3],[4,3,4]] if i==62 else [[2,3,4,3]] if end==56 else [[2,3,3,2,3],[3,3,4,3]]
                sections=[]
                j=0
                for length,ns in zip(sizes,counts):
                    pos=0
                    row=[]
                    for n in ns:
                        pos=min(pos,length-n)
                        row.append((runs[j][0],pos,n,runs[j][1]))
                        pos+=n
                        j+=1
                    check(pos==length and length>=max(ns),f'Prefetch {i}: {sizes}')
                    sections.append(row)
                check(j==len(runs),'Beat length')
            check(sections,f'Insufficient transfers {i}/{end} {sizes} {len(runs)}')
            for (line,row,first,tiles,planes),section in zip(parts,sections):
                parts=pulses(i,line,len(section))
                for j,(address,pos,n,short) in enumerate(section):
                    col=first+pos
                    active=planes
                    if parts:
                        col,n,active=reveal(parts,j,left,tight,short)
                    tile=used//4*32+used%4*4
                    used+=1
                    check(tile<0x170 and (not short or n==2),'Tile assignment')
                    records.append((address,row,col,tile,n,w.strip(active,col*8,n),short))
                frames.append((line,row,planes,section[-1][0],page))
            start=end
        check(start==len(records)==len(cells),'Missing cell')
        result[i]=records,frames
    return result


if __name__=='__main__':
    p=plans(base.read())
    masks=set(mask for records,frames in p.values()for _,_,_,_,_,mask,_ in records)
    print(len(p),len(masks),sum(map(len,masks)))
