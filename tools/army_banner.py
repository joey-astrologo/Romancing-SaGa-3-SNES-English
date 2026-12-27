"""Live-name banners and siege reports in the mass combat message directory."""
from . import army_captains as a, checkpoint
from .remaster import check

base,t,r,c,w,src=a.base,a.t,a.r,a.c,a.w,a.src
raw,word,long=a.raw,a.word,a.c.long
pad=t.a.p.delay
WIDE=range(0x1b00,0x3900)
PARENTS=(0xd795,0xd7ae,0xc6c9,0xc723,0xc77d)
SIEGE=(79,188)
HOURS={115:5,116:10,122:20}


class Pool:
    def __init__(self,cart):
        self.cart=cart
        self.edits=[]
        stock=r.rom_bytes()
        self.images=checkpoint.mirror_gaps(stock,cart,0x54,0x5080,0x5081)
        free=checkpoint.mirror_gaps(stock,cart,0x58,0x80,0x81)
        self.data=[(x,z)for x,z in free if z<=0x3600 or x>=0x7200]
        self.desc=[(x+1-x%2,z)for x,z in free if x>=0x3600 and z<=0x6e00]
        self.masks={}
        self.records={}
        self.variants=bytearray(512)
        self.variant_count=0
        self.words=set()
        for addr in range(0x651200,0x651230,2):
            table=0x650000+self.read(addr)
            check(all(self.read(table+j)not in WIDE for j in range(0,512,2)),'Occupied cursor range')

    def read(self,at):
        return int.from_bytes(self.cart[at:at+2],'little')

    def put(self,pc,data):
        self.edits.append((pc,self.cart[pc:pc+len(data)],bytes(data)))

    def reserve(self,data):
        pc=0x580000+checkpoint.fit(self.data,len(data))
        self.put(pc,data)
        return pc

    def jump(self,data):
        return b'\x5c'+long(self.reserve(data))

    def router(self):
        # The regular queue has 350 spare clocks. An odd descriptor offset
        # selects bank 58. Older transfers have even offsets in 65 or 56.
        cart=self.cart
        check(cart[0x650519:0x650519+len(pad(350))]==pad(350),'Queue entry')
        queue=c.gate(0x580000+0x8200,w.queue()[len(c.renderer.routines()[0]):]).replace(raw('a97c'),raw('a954'))
        dispatch=raw('4a 9004')+self.jump(pad(288)+queue)+raw('8000')*12+raw('8008 eaeaeaea eaeaeaea eaea')
        check(len(dispatch)==len(pad(350)),'Queue size')
        self.put(0x650519,dispatch)
        # Only unused addresses in the old mask bank are transfer IDs.
        # Keep both sides of the mask range at the earlier clock.
        def normal(ticks):
            return raw('a8290f00 18 6fde0300 8fde0300 98 29f0ff')+t.a.finish(0x71,pad(ticks))
        low,high=normal(92),normal(58)
        begin=raw('0a 1a')+c.gate(0x580000+0x8200,w.begin()[3:])
        # 398 + 32 + 86 to the new entry. ASL / INC is ten clocks
        # faster than EOR / ASL. The queue has the Scilla 60-clock test.
        delay=w.DELAY-c.renderer.COST-112+10-60
        # When a live name precedes this run the short DMA can fall on
        # any step. Index the eight possible phases by the native count.
        table=self.reserve(bytes(self.variants))
        phased=(raw('e90037 0a0a0a0a 8507 afdb0300 290700 0a 0507 aa bf')+
                long(table)+begin[2:]+w.delay(delay-46-264)+raw('e220 5cca11c3'))
        fixed=begin+w.delay(delay-40)+raw('e220 5cca11c3')
        wide=raw('c90037 b0')+bytes([len(fixed)])+fixed+phased
        gate=raw('c9001b 90')+bytes([5+len(high)])+raw('c90039 90')+bytes([len(high)+len(low)])+high+low+wide
        check(cart[0x651155:0x651159]==raw('a8290f00'),'Mask dispatcher')
        self.put(0x651155,self.jump(gate))

    def captains(self,keys):
        # Doubling the low byte gives neighboring addresses distinct
        # entries. The full word still has to match.
        table=bytearray(512)
        parents=(*PARENTS,*keys)
        for parent in parents:
            j=(parent&255)*2
            check(j and table[j:j+2]==bytes(2),'Captain collision')
            table[j:j+2]=word(parent)
        table[:2]=word(1)
        pos=self.reserve(table)
        gate=raw('ad5bc9 29ff00 0a aa bf')+long(pos)+raw('cd5bc9 f018 f000 ea 5c00b668')
        self.put(0x662aab,gate)
        self.put(0x662b00,t.v.f.delay(370)+raw('5cad0fc3'))
        self.put(0x662b0d,t.v.f.delay(1860)+raw('5c201866'))

    def cursor(self,pc,index):
        page,k=divmod(pc-src.DATA,256)
        at=0x650000+self.read(0x651200+2*page)+2*k
        check(0<=page<24 and self.read(at)==0 and at not in self.words,'Occupied draw')
        self.words.add(at)
        self.put(at,word(index))

    def index(self,job):
        pc,y,x,tile,n,mask,short=job
        if mask not in self.masks:
            offset=checkpoint.fit(self.images,len(mask))
            self.put(0x540000+offset,mask)
            self.masks[mask]=offset
        desc=c.renderer.describe(y,x,tile,n,self.masks[mask],short)
        if desc not in self.records:
            index=checkpoint.fit(self.desc,len(desc))
            check(index%2==1 and index//2 in WIDE,'Transfer offset')
            self.put(0x580000+index,desc)
            self.records[desc]=index//2
        return self.records[desc]

    def install(self,job):
        self.cursor(job[0],self.index(job))

    def dynamic(self,jobs):
        check(self.variant_count<32 and len(jobs)==8,'Variable DMA table')
        addr=jobs[0][0]
        for k,job in enumerate(jobs):
            check(job[0]==addr and job[-1]==(k==0),'Variable column')
            j=16*self.variant_count+2*k
            self.variants[j:j+2]=word(2*self.index(job)+1)
        self.cursor(addr,0x3700+self.variant_count)
        self.variant_count+=1

    def line(self,title,y,run,start,*,tight=False,left=None,parts=None,shorts=None,variable=False):
        banner=y>=18
        if left is None:
            left=10 if banner else 65
        ink=w.lettering(title,left,tight)
        planes=w.planar(ink)
        first=min(x for x,v in planes[1])//8
        end=max(x for x,v in planes[1])//8+1
        check((1<=first<end<=31 if banner else 7<=first<end<=25),'Lettering '+title)
        if shorts is None:
            shorts=[j%8==0 for j in range(len(run))]
        chunks=w.chunks([end-first],list(zip(run,shorts)))
        check(chunks,'Line too long '+title)
        if parts:
            check(len(parts)==len(run) and ''.join(parts)==title,'Missing beat')
            parts=[''.join(parts[:j+1])for j in range(len(parts))]
        for j,(addr,u,n,short) in enumerate(chunks[0]):
            col=first+u
            active=planes
            if parts:
                col,n,active=c.base.cues.reveal(parts,j,left,tight,short)
            k=start+j
            tile=k//5*32+k%5*3
            check(tile<0x170,'Tile budget')
            job=addr,y,col,tile,n,w.strip(active,col*8,n),short
            if variable and j==0:
                self.dynamic([(*job[:-1],k==0)for k in range(8)])
            else:
                self.install(job)
        return ink


def siege(pool,i,runs):
    intro=[pc for run in runs[:4] for pc in run]
    pool.line('Battle report!',3,intro,0,parts=['B','at','tle',' re','po','rt','!'])
    subject='archers' if i==79 else 'trebuchets'
    for j,title in enumerate(['The '+subject+' are','ready to fire!']):
        run=runs[4+j]if i==79 else [v[0]for v in runs[4+j*9:13+j*9]]
        parts=None
        if i==188:
            parts=(['Th','e t','re','bu','ch','et','s',' a','re']if not j else
                   ['re','a','dy',' t','o',' f','ir','e','!'])
        pool.line(title,5+2*j,run,7+j*9,parts=parts)
    pool.cursor(runs[-3][0],0x4030)
    pool.line('can now deploy',5,runs[-2],12)
    pool.line(subject+'!',7,runs[-1],19)


def diversion(pool,i,runs):
    tail='the diversion for '+str(HOURS[i])+' hours!'
    if i==115:
        pool.line('succeeded in maintaining',20,runs[0]+runs[1][:5],15,tight=True,
                  shorts=[True,True,False,False,False,False],variable=True)
        pool.line(tail,22,runs[1][5:],21,tight=True,shorts=[False]*3+[True,False,False])
        return
    pool.cursor(runs[0][0],0x4030)
    if i==116:
        groups=['succeeded in maintaining',tail]
        jobs=[runs[1][:6],runs[1][6:]]
    else:
        groups=['succeeded in maintaining the diversion for','20 hours! The mission is a resounding success!']
        alljobs=runs[1]+runs[2]
        jobs=[alljobs[:11],alljobs[11:]]
    shorts={pc:j%8==0 for run in runs[1:]for j,pc in enumerate(run)}
    for j,(title,run)in enumerate(zip(groups,jobs)):
        pool.line(title,20+j*2,run,15+11*j,tight=bool(j),shorts=[shorts[pc]for pc in run])


def gate(pool,run):
    # Nine cells on the same row as a variable-length name. Plan the
    # same 25 tiles in every alignment, always keeping six DMA requests.
    title="succeeds in storming the castle gate!"
    planes=w.planar(w.lettering(title,10))
    length=max(x for x,y in planes[0])//8
    matrix=[]
    for phase in range(8):
        steps=[(addr,(phase+j)%8==0)for j,addr in enumerate(run)]
        layout=w.chunks([length],steps)
        check(layout,'Gate width')
        matrix.append(layout[0])
    for j,addr in enumerate(run):
        rows=[]
        for k in range(8):
            pc,u,n,short=matrix[(k-j)%8][j]
            tile=(j//5+3)*32+j%5*3
            rows.append((pc,22,u+1,tile,n,w.strip(planes,(u+1)*8,n),short))
        pool.dynamic(rows)


def compiled(cart):
    pool=Pool(cart)
    pool.captains([0xcb30,0xd446,0xce96,0xceb6,0xcf33,0xc7e8])
    for i,pc,data in src.directory(cart):
        runs=src.runs(pc,data)
        if i==51:
            gate(pool,runs[0])
        elif i in SIEGE:
            siege(pool,i,runs)
        elif i in HOURS:
            diversion(pool,i,runs)
    pool.router()
    return pool


def changes(cart):
    return compiled(cart).edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
