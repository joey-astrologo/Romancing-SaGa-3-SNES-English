"""Find whole-word line breaks within the original uninterrupted army text."""
from functools import lru_cache
from . import army_notices as t
from .remaster import check

src=t.src


@lru_cache(maxsize=4096)
def width(text):
    return t.m.m.latin.compose(text,t.m.m.batch.FONT)[1]


def fit(lines,limits):
    """Only break at spaces. Retain all fitting Steam breaks where possible."""
    words=' '.join(lines).split()
    @lru_cache(None)
    def search(pos,k):
        if k==len(limits):
            return (0,()) if pos==len(words) else None
        choices=[]
        for end in range(pos+1,len(words)-(len(limits)-k-1)+1):
            title=' '.join(words[pos:end])
            w=width(title)
            if w>limits[k]:
                break
            rest=search(end,k+1)
            if rest is not None:
                score,tail=rest
                # Prefer existing line boundaries, then balanced widths.
                cost=w*w + 100000*(title!=lines[k])
                choices.append((cost+score,(title,)+tail))
        return min(choices,default=None)
    answer=search(0,0)
    return answer[1] if answer else None


def groups(text):
    """Keep commands and operands intact. Only a single $24 permits reflow."""
    parts=src.TAG.split(text)
    result=[]
    for j in range(0,len(parts),2):
        if parts[j].strip():
            if j>=2 and parts[j-1]=='24' and parts[j-2].strip():
                result[-1].append(parts[j].strip())
            else:
                result.append([parts[j].strip()])
    return result


def extra(cart,rows):
    done=src.direct(cart,rows)
    more={}
    for i,pc,data in src.directory(cart):
        if rows[i]['group']!='Static' or i in done:
            continue
        runs=src.runs(pc,data)
        left,right=(groups(rows[i][field])for field in ('source','target'))
        if list(map(len,left))!=list(map(len,right)) or sum(map(len,left))!=len(runs):
            continue
        labels=[]
        for lines in right:
            cells=runs[len(labels):len(labels)+len(lines)]
            new=fit(lines,[t.available(len(run)) for run in cells])
            if not new:
                break
            check(' '.join(new)==' '.join(' '.join(lines).split()),'Changed wording')
            labels.extend((title,run,width(title)) for title,run in zip(new,cells))
        else:
            more[i]=labels
    return more


if __name__=='__main__':
    cart=t.base.read()
    for i,labels in extra(cart,src.roster(cart)).items():
        print(i,' / '.join(s for s,run,w in labels))


def trial():
    cart=t.base.read()
    rows=src.roster(cart)
    return t.checkpoint.compose(cart,t.base.SHA,t.changes(cart,extra=extra(cart,rows)))
