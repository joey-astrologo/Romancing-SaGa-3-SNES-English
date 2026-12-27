"""Katarina's audience with the impostor and the theft of the Masquerade."""
from contextlib import closing
import sqlite3
from . import frostfall as prior,field_blocks,town_choices as town,batch,residents,field_voices as voices,betrothal
from .remaster import check

base,r,h=prior.base,prior.r,prior.h
ROOT=r.WORK/'impostor'
NAMES={'lady':'Katarina','short':'I','wide':'WWWWWWWW'}
CASES={k:(0xb59,'','30=0 31=0 32=0 33=0 34=0 35=0 36=1 37=c a9=6',1)for k in NAMES}
RESUME_PC=dict.fromkeys(CASES,0x555851)


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/('theft-'+key)


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    extra=dict(RS_EVENT='B59',RS_NATIVE='FCCA7B',RS_END='3CD01B',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=CASES[key][2],RS_TOWN_PARTY='1',RS_TOWN_TIMED='1',RS_TOWN_LIMIT='6500',
               RS_TOWN_THEFT='1',RS_TOWN_LAST='11',RS_TOWN_NEXT='13',RS_TOWN_LEADER='7',
               RS_TOWN_NAME=encoded(7,'stock' if key=='lady' else NAMES[key]).hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


# Original B59 offsets. Each call returns to a two-byte skip over the old
# passage. Preserve the event limit used by the throne name renderer.
SPANS={
    0x96c:(659,788,[(71792,660,675),(71809,710,715),(71820,738,746),(71829,748,763),
                     (71837,765,774),(71842,784,788)]),
    0x96d:(789,919,[(71847,790,809),(71856,815,864),(71869,866,900),(71880,903,919)]),
    0x96e:(979,1098,[(71913,980,993),(71924,994,1001),(71936,1020,1056),
                      (71953,1064,1080),(71959,1088,1098)]),
    0x96f:(1174,1275,[(71999,1175,1217),(72014,1229,1236),(72018,1238,1243),(72032,1269,1275)])}
LINES={0xb59:tuple(n for _,_,parts in SPANS.values()for n,_,_ in parts)}
BANKS={'46':(0x96c,0x96d),'4A':(0x96e,0x96f)}
WIDE=(71792,71829,71837,71847,71856,71869,71913,71936,71999)
ORIGIN=0x555856-647
CHOICES=()


def japanese(ops,glyphs):
    def token(op):
        if op.code==0x3a:
            check(op.args==(16,),'Sword variable')
            return '[*item $10]'
        return betrothal.native([op],glyphs)
    return ''.join(token(op) for op in ops)


def source():
    cart=base.read()
    entries,forms=town.archive()
    entry=entries[0xb59]
    original=town.event_rebuild.encode(entry,forms)
    check(entry['start']==0x3cca7b and len(original)==1440 and
          cart[entry['start']:entry['start']+1440]==original and
          cart[0x555856:0x555b6f]==original[647:] and original[976:979]==h('401034'),'Masquerade scene')
    used={x for e in entries for op,args,_ in e.get('ops',()) if op in (-1,-2,0x30,0x32)for x in args}
    check(all(entries[i].get('empty') and i not in used for i in SPANS),'Occupied palace helper')
    return original,voices.decode(entry['ops'],forms)


def control(n,pre):
    if n==71792:
        check(pre==h('28'),'Katarina window')
        return h('4f1d28')
    if n==71809:
        check(pre.startswith(h('2b20')),'Opening timer')
        return h('2b50')+pre[2:]
    if n in (71829,71913):
        check(pre.endswith(h('29')),'Impostor speech')
        return pre[:-1]+h('4f1d29')
    if n==71842:
        return pre+h('24')
    if n==71936:
        check(pre.startswith(h('480004e70f1100172e2c'))and pre.endswith(h('29')),'Sword presentation')
        return pre[:-1]+h('4f1d294f40')
    if n==71953:
        return pre+h('4f40')
    if n==71959:
        return pre+h('2c24')
    if n==72018:
        check(pre==h('2b20'),'Theft timer')
        return h('2b3824')
    return pre


def groups(cart):
    check(r.sha(cart)==base.SHA,'Palace parent')
    original,ops=source()
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(prior.fairies.GLYPHS)
        for category,slot,name in [('items',52,'Masquerade'),('places',8,'Loanne'),('characters',6,'Monika')]:
            a,raw,en=db.execute("select offset,raw,unity_en from slots where category=? and slot=?",(category,slot)).fetchone()
            check(cart[a:a+len(raw)]==raw and en==name,'Sword scene '+name)
        for k,(cursor,last,spans) in SPANS.items():
            rows=[]
            for n,start,end in spans:
                pre=control(n,original[cursor:start])
                group=[x for x in ops if start<=x.pc<end]
                check(group[0].pc==start and group[-1].end==end,'Source boundaries')
                ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
                check(residents.japanese(japanese(group,glyphs))==residents.japanese(ja)!='','Impostor '+str(n))
                en=en.replace('[*member $00]','@').replace('[*NPCname $06]','Monika')
                en=en.replace('[*place $08]','Loanne').replace('[*item $10]','Masquerade')
                row,=betrothal.render(n,'w' if n in WIDE else 's',[(None,ja,en)])
                row.update(pre=pre,post=h('2c')if group[-1].code==44 else b'')
                if n==71959:
                    # Keep her realization visible before the actor change.
                    check(end==1098 and original[end:end+4]==h('41018901'),'Disguise cue')
                    row['post']=h('2b20')
                rows.append(row)
                cursor=end
            check(cursor==last,'Unconsumed passage')
            result[k]=rows,b''
    return result


def changes(cart):
    groups_by_id=groups(cart)
    survey=field_blocks.cartridge_audit.survey(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(groups_by_id.pop(i)) for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not groups_by_id,'Missing scene')
    for i,(start,end,_) in SPANS.items():
        a=ORIGIN+start
        edits.append((a,cart[a:a+4],i.to_bytes(2,'big')+bytes([0x4e,end-start-4])))
    return edits


def combined(cart):
    return changes(cart)+prior.changes(cart)


def candidate():
    cart=base.read()
    return prior.checkpoint.compose(cart,base.SHA,combined(cart))


trial=candidate
