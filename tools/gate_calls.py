"""The four entrances to the Abyss Gates, up to the native battle command."""
from . import captain,field_voices as voices,town_choices as town,residents,batch
from .remaster import check

h=bytes.fromhex
# Gate script, quest nibble, and Steam's two choices and challenge at each location.
GATES={
    'sea':(0x61a,0x89,34541,34543,34567),
    'fire':(0x69b,0x8a,41399,41401,41424),
    'wind':(0x57f,0x8b,52857,52859,52882),
    'earth':(0x6c3,0x88,74234,74236,74254),
}
INDEX={0x742:'34743w',0x743:'34760s:2',0x744:'37460s:1:0bce',0x75b:'35546s:2'}
for i,_,yes,no,taunt in GATES.values():
    INDEX[i]=f'{yes}m {no}m'
    INDEX[i+1]=f'{taunt}w'
SHOUTS=(37460,37479,37482,37496)


def warnings(db):
    """Steam separates the conditional endings of the BCE warning into four records."""
    labels=[]
    texts=['','']
    sources=[]
    for n,roles in zip(SHOUTS,(range(3),[3],range(4,7),[7])):
        label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
        labels.append(label)
        sources.extend([n]*len(roles))
        for i,text in enumerate((ja,en)):
            if len(roles)==1:
                tag=voices.TAGS[roles[0]]
                text=f'[*{tag}]{text}[*end{tag}]'
            texts[i]+=text
    return dict(label=' / '.join(labels),ja=texts[0],en=texts[1],line=37460),sources


def script_rows(i,cart,db,glyphs):
    rows=[]
    for n,mode,pre,ops in captain.passages(i,cart,INDEX):
        if n is None:
            return rows,pre
        if i in (0x743,0x744,0x75b):
            if i==0x744:
                record,sources=warnings(db)
            else:
                label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
                record=dict(line=n,label=label,ja=ja,en=en)
            versions=voices.variants(cart,record,ops,glyphs,{(34760,3):('しよう。','するぞ。')})
        else:
            record=town.source_row(db,glyphs,n,ops)
            versions=[(None,record['ja'],record['en'])]
        block=[]
        for roles,jp,en in versions:
            label=record['label']
            width,height=(14,4) if mode=='w' else (9,3)
            if mode=='m':
                height=1
                # Keep the initial observation on screen with both answers.
                if not rows:
                    check(pre.endswith(h('4d4b002807422526')),'Gate menu')
                    pre=pre[:-8]+h('4f1d4b002807422526')
                check(batch.width(en.strip())<=128,'Gate menu width')
                pages=((en.strip(),),)
            elif mode=='w' and i!=0x742:
                check(pre.endswith(h('174d3c050a23')),'Sinistral caption')
                pre=pre[:-4]+h('3c000a224f300d00')
                pages=((' '*round((224-batch.width(en.strip()))/8)+en.strip(),),)
            else:
                pages=residents.pages(en,width,height)
            check(len(pages)==1,'New pause at a gate')
            source=n
            if i==0x744:
                source=sources[roles[0]]
                label=db.execute('select label from messages where line=?',(source,)).fetchone()[0]
            block.append(dict(line=(n,roles[0]) if roles else n,number=n,source=source,label=label,
                ja=jp,en=en,roles=roles,pages=pages,mode=mode,width=width,height=height,pre=b'',post=b''))
        if len(block)>1:
            voices.dispatch(block)
        block[0]['pre']=pre+block[0]['pre']
        if ops[-1].code in (36,44):
            block[-1]['post']=ops[-1].encode()
        if i==0x742:
            block[-1]['post']+=h('24')
        rows.extend(block)
