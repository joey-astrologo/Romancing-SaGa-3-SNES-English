"""Army formation display checks from the retained second army encounter."""
from . import checkpoint, oregano_menu_victory as v, oregano_menu_awards as awards, camellia as base
from .remaster import check

r=base.r
ROOT=r.WORK/'army-forms'
SEED=r.WORK/'sorrel/awards/luna/41000.state'


IDS=tuple(i for i in range(1,29) if i!=14)
PAIRS=tuple(zip(IDS[::2],IDS[1::2]+(1,)))
START,STEP=565,142


m,raw,word=awards.m,awards.raw,awards.word
SOURCE=0x3d5740
TABLE=0x681700
GATE=0x681000


def names(parent):
    check(r.sha(parent[SOURCE:SOURCE+384])=='cd815eaa9d82b12408e706e7ce824583ef0440f327ccefbfe714efe4c32b5f10','Army roster')
    with m.closing(m.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={raw(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
        glyphs.update({raw(k):v for k,v in [('237f','縦'),('21a3','列'),('22a2','央'),('231d','背')]})
        rows={}
        for idx,ja,en in db.execute("SELECT id,ja,en FROM strings WHERE category='army_formations' ORDER BY id"):
            pos=SOURCE+(idx-1)*12
            name=''
            for _ in range(6):
                n=1+(parent[pos]<0x24)
                name+=glyphs[parent[pos:pos+n]]
                pos+=n
            # SFC shares the long vowel stroke and the numeral in 一味.
            check(name.strip().replace('ー味','一味')==ja,'Formation mismatch '+str(idx))
            if ja.startswith('テスト'):
                check(en is None,'New translated test row')
            else:
                check(en,'Missing English formation')
                rows[idx]=en
    check(tuple(rows)==IDS and all(rows[k]==en for k,_,en,*_ in v.f.NAMES),'Formation archive')
    check(all(rows[k]==en for k,_,en,_ in awards.FORM.values()),'Award titles')
    return rows


def lettering(text):
    mask,width=m.latin.compose(text,m.batch.FONT)
    left=min((96-width)//2,84-width)
    check(left>0,'Clipped formation '+text)
    return {(x+left,y)for x,y in mask}


def changes(parent):
    stock=r.rom_bytes()
    gaps=checkpoint.mirror_gaps(stock,parent,0x68,TABLE&65535,(TABLE&65535)+1536)
    # A formation used as a newly earned strategy also has a suffix. Preserve
    # both C95B script selectors and compensate for TAY and the taken branch.
    suffix=raw('bf005069')+awards.finish(0x69,awards.p.delay(116-20))
    # Former FD57 misses used 52 fewer master clocks than Column, Echo Ctr
    # and the FD58 fallback. Bit 14 of the mask address marks the short path.
    brief=awards.finish(0x68,awards.p.delay(14))[1:]
    normal=awards.finish(0x68,awards.p.delay(60))[1:]
    label=raw('98 890040 f0')+bytes([len(brief)])+brief+normal
    gate=(raw('a8 ad5bc9 c925a5 f0')+bytes([len(label)+5])+
          raw('c9a5a5 f0')+bytes([len(label)])+label+suffix)
    check(any(a<=0x1000<0x1000+len(gate)<=b for a,b in gaps),'Formation reader collision')
    gaps=[(a,b) for a,b in gaps if not a<=0x1000<b]
    # FD52..55 were already dispatched. The clear carry from CMP makes
    # SBC #55FF subtract 5600. Include a blank FD56 page to avoid aliasing.
    edits=[(0x68bc51,raw('c90500d045 afd60300 29ff00 0aaa bf00ce68'),
            raw('c90700b045 afd60300 e9ff55 0aaa bf001768')),
           (0x68bc69,raw('a8840ca9'),raw('5c001068')),
           (0x695425,raw('bf005269'),raw('bf005069'))]
    def add(pc,data):
        edits.append((pc,stock[pc-0x400000:pc-0x400000+len(data)],bytes(data)))
    add(GATE,gate)
    table=bytearray(1536)
    addresses={}
    for idx,text in names(parent).items():
        key=(text,idx<=16 and idx not in (1,7))
        if key not in addresses:
            art=bytearray(256)
            awards.strip(art,lettering(text),0,6)
            options=[(a,b) for a,b in gaps if (a>=0x4000 if key[1] else b<=0x4000)]
            addr=checkpoint.fit(options,256)
            run=next(pair for pair in gaps if pair[0]==addr)
            gaps.remove(run)
            gaps.append((addr+256,run[1]))
            addresses[key]=addr
            add(0x680000+addr,art)
        pos=SOURCE+(idx-1)*12
        for j in range(6):
            pos+=1+(parent[pos]<0x24)
            off=(pos-0x3d5600)*2
            check(not any(table[off:off+2]),'Duplicate formation cursor')
            table[off:off+2]=word(addresses[key]+m.glyph(j))
    add(TABLE,table)
    return edits


def trial():
    parent=base.read()
    return checkpoint.compose(parent,base.SHA,changes(parent))


def play(key):
    c,lib=v.CORE,v.bridge()
    seed=SEED.read_bytes()
    check(r.sha(seed)=='b3e97d000f4f5babc655c353c5275167b809a8233c13e75e11524fbcf62ea3aa','Army checkpoint')
    shots={450:'prompt',802:'select',1060:'decision'}
    if key=='matrix':
        buf=v.ctypes.create_string_buffer(len(seed))
        shots={START+(i+1)*STEP-1:f'rows-{a}-{b}' for i,(a,b) in enumerate(PAIRS)}
    def button(t,hero):
        if t==1:
            return None
        if t==2:
            check(lib.retro_unserialize(seed,len(seed)),'Invalid army seed')
        ptr=lib.retro_get_memory_data(2)
        if key=='matrix' and t>=START:
            i,tick=divmod(t-START,STEP)
            if not tick:
                if not i:
                    check(lib.retro_serialize(buf,len(buf)),'Formation snapshot')
                else:
                    check(lib.retro_unserialize(buf,len(buf)),'Formation reset')
                v.ctypes.memmove(ptr+0x34e,bytes(k-1 for k in PAIRS[i]),2)
        ram=v.ctypes.string_at(ptr,131072)
        log.write(f"{t} {ram[0x3d6:0x3d9].hex()} {ram[0x34a]} {ram[0x361:0x363].hex()} {r.sha(ram[0xf000:0x10000])}\n")
        if key!='matrix' and t in (564,580,601,640,799):
            v.Path(f'{t}.bin').write_bytes(ram)
        if key=='matrix':
            return c.A if t>=START and 11<=tick<16 else None
        if t in range(576,581) or t in range(881,886):
            return c.A
    with v.patch.dict(c.NATURAL,{'khalid':shots}),v.patch.object(c,'button',button),\
            v.patch.object(c,'natural_shots',return_value=shots),v.Path('trace.tsv').open('w') as log:
        c.run(r.CORES/'snes9x_libretro.dylib',v.Path(v.os.environ['RS_ARMY_CART']),r.fills()['FF'],'khalid')


def capture(cart,key,*,root=ROOT,module="tools.army_forms"):
    import tempfile
    folder=root/r.sha(cart)[:8]/key
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=v.Path(tmp)/'test.sfc'
        path.write_bytes(cart)
        with (folder/'run.log').open('w')as log:
            v.subprocess.run([v.sys.executable,'-B','-m',module,key],cwd=folder,check=True,
                stdout=log,stderr=v.subprocess.STDOUT,timeout=90,env=dict(v.os.environ,RS_ARMY_CART=str(path),
                HOME=tmp,RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))
        check(path.read_bytes()==cart,'Changed replay image')
    (folder/'sha256.txt').write_text(r.sha(cart))


if __name__=='__main__':
    play(v.sys.argv[1])
