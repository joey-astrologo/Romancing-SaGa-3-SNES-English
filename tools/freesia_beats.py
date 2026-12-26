"""Compare the warehouse laugh spacing without changing the first Freesia trial."""
from PIL import Image
from . import freesia_check as c
from .remaster import check

t,r,q=c.t,c.r,c.q
ROOT=q.ROOT/'beats'
SHA='5e5feadb5bb199f3c7a039be4dfedcc85ebcdf1eb070e12ccf1fa65dd16c20ec'
LOCATIONS=(0x4256da,0x4256e8,0x4256f6,0x425705,0x42570a)
TICKS=(28564,28586,28608,28632,28990)


def offsets():
    """Shift the start of each subsequent Ha by one additional pixel to the left."""
    return [(n,bytes((v,)))for n,v in zip(LOCATIONS[1:],(0x53,0x58,0x57,0x55))]


def adjust(image):
    original=list(q.batch.cartridge.encode_blocks('Ha Ha Ha Ha',5,q.batch.FONT,limit=8))
    check(all(image[n:n+len(b)]==b for n,b in zip(LOCATIONS,original)),'Changed laughter spacing')
    trial=q.yew.join(image,image,offsets())
    data=b''.join(trial[n:n+len(b)]for n,b in zip(LOCATIONS,original))
    wanted={(x+i*17,y)for i in range(4)for x,y in c.latin.compose('Ha',q.batch.FONT)[0]}
    check(q.batch.decode(data)==(wanted,5),'Changed four-beat spacing')
    return trial


def capture(root,base):
    for name,cart in [('five',base),('four',adjust(base))]:
        t.c.capture(root/name,cart,t.route(True)[:32300],TICKS,state=t.ROOT/'trial/s27730.bin')


def gallery(root=ROOT):
    blocks=['<!doctype html><html lang="en"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>Robin’s four laughs · Freesia</title><style>'+c.STYLE+'</style>',
            '<main><small>ROMANCING SAGA 3 / FREESIA</small><h1>Robin’s four laughs</h1>',
            '<p>Each pair shows the same real Snes9x frame. The four sounds appear 22 frames '
            'apart. Compare the right edge of the third “a” while the scene waits for the fourth beat.</p>',
            '<aside><b>A</b> uses the standard 5 px gap. The third “a” lacks its last two columns '
            'for 22 frames, about 0.37 s. <b>B</b> uses an even 4 px gap for this laugh only. '
            'All three letters “a” finish on their own beats. Both versions complete the fourth '
            'beat one frame after it begins. The dialogue, timing and return to play match.</aside>']
    for i,n in enumerate(TICKS):
        blocks.append('<h2>'+('Beat '+str(i+1) if i<4 else 'Full speech')+f' · frame {n}</h2><section>')
        for name,label in [('five','A · 5 px'),('four','B · 4 px')]:
            blocks.append(c.pic(root,root/name/f't{n}.png',label))
        blocks.append('</section>')
    return '\n'.join(blocks+['</main></html>'])


def verify(root=ROOT):
    traces=[]
    for name,digest,gap in [('five',t.SHA,5),('four',SHA,4)]:
        rows,_=c.poppy_check.read(root/name,digest,t.route(True)[:32300],TICKS,[],27730)
        traces.append(rows)
        for i,n in enumerate(TICKS[:4]):
            want={(16+x+k*(13+gap),79+y)for k in range(i+1)for x,y in c.latin.compose('Ha',q.batch.FONT)[0]
                  if i==3 or x+k*(13+gap)<16*(i+1)}
            with Image.open(root/name/f't{n}.png')as im:
                got={(j%256,j//256)for j,p in enumerate(im.getdata())if p==(255,255,255)}
            check(want==got,'Changed beat '+str(i))
    check(all(x[:13]==y[:13] and x[14]==y[14] for x,y in zip(*traces)),'Laughter timing or gameplay changed')
    return len(traces[0])


def verify_compact(folder=q.ROOT/'compact',reference=t.ROOT):
    """Require the same waits and campaign state, plus the new ink on exactly two frames."""
    cart=adjust(q.build(q.parent()))
    check(r.sha(cart)==SHA,'Wrong four-pixel candidate')
    _,tape,shots=t.inputs('cold',True)
    a,b=[c.poppy_check.read(root/'trial',digest,tape,shots,shots+list(t.CHECKPOINTS),0)
         for root,digest in ((reference,t.SHA),(folder,SHA))]
    check(all(x[:13]==y[:13]and x[14]==y[14]for x,y in zip(a[0],b[0])),'Four-pixel timing changed')
    for k,before in a[1].items():
        diff={i for i,(x,y)in enumerate(zip(before,b[1][k]))if x!=y}
        check(all(0x1f60<=i<0x1f80 or k==28620 and (0xc800<=i<0xca00 or 0xd300<=i<0xd400)for i in diff),
              'Unexpected four-pixel memory difference')
    for n in (*shots,len(tape)):
        if n in (28620,28990):
            with Image.open(folder/'trial'/f't{n}.png')as im:
                got={(j%256,j//256)for j,p in enumerate(im.getdata())if p==(255,255,255)}
            want={(16+x+17*k,79+y)for k in range(3 if n==28620 else 4)
                  for x,y in c.latin.compose('Ha',q.batch.FONT)[0]}
            if n==28990:
                for j,line in enumerate(q.source(q.parent())[1][79475][0]):
                    want.update((16+x,95+16*j+y)for x,y in c.latin.compose(line,q.batch.FONT)[0])
            check(got==want,'Incomplete laugh')
        else:
            check((folder/'trial'/f't{n}.png').read_bytes()==(reference/'trial'/f't{n}.png').read_bytes(),
                  'Unexpected picture change')
    for file in ('selector/lookups.tsv','markers/routes.bin'):
        check((folder/file).read_bytes()==(reference/file).read_bytes()and
              ((folder/file).parent/'sha256.txt').read_text().strip()==SHA,'Changed compact routing')
    return len(tape)


BOUNDARIES=((28554,28576,28598,28620,28621),(28555,28577,28599,28622))


def record_edges(root,base):
    # Separate last and first frames because the boot harness rejects duplicate captures.
    for name,cart in [('five',base),('four',adjust(base))]:
        for i,ticks in enumerate(BOUNDARIES):
            t.c.capture(root/f'{name}-{i}',cart,t.route(True)[:28990],ticks,state=t.ROOT/'trial/s27730.bin')


def verify_edges(root=ROOT):
    for name,digest in [('five',t.SHA),('four',SHA)]:
        for i,ticks in enumerate(BOUNDARIES):
            folder=root/f'{name}-{i}'
            c.poppy_check.read(folder,digest,t.route(True)[:28990],ticks,[],27730)
            counts=[]
            for tick in ticks:
                with Image.open(folder/f't{tick}.png')as im:
                    counts.append(sum(color==(255,255,255)for color in im.getdata()))
            third=(213,279)if name=='five'else(228,297)
            check(counts==([0,76,152,*third]if i==0 else [76,152,third[0],304]),'Changed beat timing')
    return sum(map(len,BOUNDARIES))*2
