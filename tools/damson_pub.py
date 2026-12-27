"""Use the approved Myules answers in the other pub dismissal scripts."""
from . import field_blocks,town_choices,checkpoint,rosemary_pub_wide as wide
from .story_images import MEDLAR as base
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'damson'
h=bytes.fromhex
PUBS=(0x03a,0x080,0x0f7,0x49d,0x504,0x59f,0x5cb,0x5f0,0x62f,0x667,0x671,0x6f9,0x6fe,0x714,0xa0b)
LINES={i:(16132,16139) for i in PUBS}
ANCHOR=0x535590


def callers(entries,target):
    return {i for i,e in enumerate(entries) for op,args,_ in e.get('ops',())
            if op in (-1,-2,0x30,0x32) and target in args}


def original(cart):
    entries,_=town_choices.archive()
    stock=r.rom_bytes()
    check(callers(entries,0xb32)==set(PUBS)-{0x6f9}|{0x49e,0x4d0} and
          callers(entries,0x49e)=={0x6f9} and cart[0x3b3620:0x3b3622]==h('0b32'),'Pub call tree')
    result={}
    for i in (*PUBS,0x4d0):
        check(callers(entries,i)=={i-1},'Dismissal caller')
        e=entries[i]
        a=e['start']
        body=cart[a:a+e['length']]
        check(body==stock[a:a+len(body)] and body[0]==0x3c and body[3:6]==h('264f30') and
              body[8:13]==h('049e2b102a' if i==0x6f9 else '0b322b102a'),'Pub dismissal')
        parent=entries[i-1]
        p=parent['start']
        needle=h('0b3133ad1f')+i.to_bytes(2,'big')
        route=cart[p:p+parent['length']]
        check(route.count(needle)==1 and cart[0x410000+5*(i-1):0x410000+5*i]==bytes(5),'Pub parent')
        check(p+len(route)==a,'Disjoint dismissal scripts')
        result[i]=(body,p+route.index(needle)+2,a)
    return result


def scripts(cart):
    wide.d.source()
    template=cart[ANCHOR:0x53563f]
    check(r.sha(template)=='89ccf5af37def0a7afe9dc05e1e5dfa0eb86fc1488b518d4eea2cc6c62e34aa5','Myules script')
    marks=[j for j in range(0x92) if cart[wide.d.p.gate.marker(ANCHOR+j)]>>((ANCHOR+j)%8)&1]
    check(len(marks)==19,'Myules markers')
    built={}
    for i,(body,_,_) in original(cart).items():
        script=field_blocks.Script()
        script.raw(template[:0x92])
        script.data[10:22]=body[:12]
        for j in (24,93):
            check(script.data[j:j+8]==h('3c030e234f300805'),'Wide window')
            x,y=body[1:3]
            # Grow three tiles on each side where possible. Leave the
            # tail at its original screen coordinate, including lower tails.
            left=min(10,max(0,x-3))
            top=y if body[7]&1 else y-2
            tail=body[6]+x-left
            if i==0x4d0:
                left,top,tail=x,y,8
            script.data[j:j+8]=bytes([0x3c,left,top,0x23,0x4f,0x30,tail,body[7]])
        script.raw(body[12:])
        script.marks=marks.copy()
        if i==0x4d0:
            check(script.data==template,'Different Myules timing')
        else:
            built[i]=script
    return built


def changes(cart):
    return field_blocks.edits(cart,scripts(cart),bank='46')


def build(cart):
    return checkpoint.compose(cart,base.SHA,changes(cart))
