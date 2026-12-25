"""Verify the Funds replay after event 842, first alone and then in Fennel."""
from unittest.mock import patch

from PIL import Image, ImageChops

from . import dill_checks, fennel as f, fennel_input, sycamore_digits as digits, thyme_checks
from .remaster import check

r=f.r
DILL=f.d.FINAL/'after'
STORY=r.WORK/'fennel-palace/funds3'
AFTER=f.FINAL/'after'
OFFSETS=(36,39,40,41,90,210)
STARTS=tuple(7860+240*i for i in range(len(digits.VALUES)))
TILES=tuple(map(bytes.fromhex,(
    '00ff00dde7108338a558d300ff00b50000000022000800440426103c0000004a',
    '00ff00bbe708c11ca51acb00ff00ad0000000044001000222064083c00000052')))
# Two remnants of the bedroom text. The first is replaced on the first exit.
TEXT=((0x6ec0,0x7000,'e31032db79c2d3854d637d870e90b79c31bdb0420557a16f8c5e99499e293a9a',
       '608de46763dc71563978ffca113b6920f11b4b4a7e85e82029cb02a9da1cb34b'),
      (0x7000,0x8000,'bed32213095911b6f42387c73eabcb8b36e133ae1e52bbd408369d0ca20f8d20',
       'ffc0c8c79452f12335e744c88aac367c31606793be61dfff3829a6cfc85a97c0'))


def _vram(control,text,first,offset):
    """Start from reconstructed Dill VRAM. Leave all Funds cells and maps intact."""
    out=bytearray(control)
    for start,end,before,after in TEXT:
        if start==0x6ec0 and (not first or offset==210):
            continue
        check(r.sha(control[start:end])==before and r.sha(text[start:end])==after,
              'Unknown bedroom text tiles')
        out[start:end]=text[start:end]
    if offset in (36,39,40,210):
        old=control[0x2a20:0x2a40]
        check(old in TILES,'Unknown animated room tile')
        out[0x2a20:0x2a40]=TILES[1-TILES.index(old)]
    return bytes(out)


def _expected():
    """Supply each of the original 90 samples to the ordinary Sycamore checks."""
    native=digits.expected
    samples=iter((t,n,j) for t,n in zip(STARTS,digits.VALUES) for j in OFFSETS)
    text=(STORY/'7896.vram').read_bytes()

    def adapt(original,image,n,offset):
        t,value,delta=next(samples)
        check((value,delta)==(n,offset),'Changed Funds sample order')
        base=native(original,image,n,offset)
        check(base==(DILL/f'{t+offset}.vram').read_bytes(),'Changed Dill reconstruction')
        return _vram(base,text,t==STARTS[0],offset)

    return adapt


def _shift(a,b):
    t,y,x,v=map(int,a)
    frame,line,clock,value=map(int,b)
    check((t,v)==(frame,value) and ((y,x)==(line,clock) or
          (225<=line<=261 and 225<=y<=261 and abs(line-y)<=1)),
          'Changed Funds frame, brightness or visible scanline')
    return line-y,1364*(line-y)+clock-x


def _beam(pair,old,new):
    baseline=(DILL/'beam.tsv').read_text().splitlines()
    check(len(old)==len(new)==len(baseline)==6268,'Truncated brightness log')
    shifts=[]
    for ref,prior,current in zip(old,baseline,new):
        check((ref[0],ref[3])==(current[0],current[3]),'Changed original fade frame or value')
        shifts.append(_shift(prior.split(),current))
    adjacent=[x for dy,x in shifts if dy]
    check(sum(x!=0 for _,x in shifts)==2599 and max(abs(x) for _,x in shifts)==700
          and (len(adjacent),min(adjacent),max(adjacent))==(151,-662,660),
          'Unexpected Funds blank duration')


def _timing():
    for file,digest in (('beam.tsv','cfcfb2e2b461b14f07a19dac100300d748f6a12effd3136fe6b90c6fbe66ac0d'),
                        ('cost.tsv','75b6f4ddb97cafce5d91db0525e48ca09126242a0b2f5b25aa269c66dc43b931'),
                        ('trace.tsv','02491556f1d4aa5661cf5dd1d81b741a2cdda3786d441a06d446aa9a50bf752f')):
        digits._same((STORY,AFTER),file)
        check(r.sha((STORY/file).read_bytes())==digest,'Changed isolated Funds '+file)
    old,new=[(p/'cost.tsv').read_text().splitlines() for p in (DILL,STORY)]
    shifts=[]
    for i,(prior,current) in enumerate(zip(old,new)):
        a,b=prior.split(),current.split()
        check(a[:3]+a[4:]==b[:3]+b[4:],'Changed Funds transfer')
        delta=int(b[3])-int(a[3])
        if i%7==0:
            check(a[1]=='C5DB79' and -40<=delta<=16,'Changed caller')
            shifts.append(delta)
        elif i%7==1:
            check(a[1]=='C5DB7F' and shifts[-1]==delta,'Changed caller duration')
        else:
            check(not delta,'Changed reader timing')
    check(len(old)==len(new)==105 and sum(bool(x) for x in shifts)==8,'Changed caller shifts')


def _pictures():
    rooms={(DILL/f'{t+j}.png').read_bytes() for t in STARTS for j in range(202,219)}
    for p,same in ((STORY,[5,12]),(AFTER,[11])):
        # Compare the exact poses in each independent run. The order of
        # room animations varies even with matching brightness writes.
        check([i for i,t in enumerate(STARTS) if (p/f'{t+210}.png').read_bytes()==
               (digits.ROOT/f'before/{t+210}.png').read_bytes()]==same,'Different torch sequence')
        for t in STARTS:
            digits._same((DILL,p),f'{t+90}.png')
            name=f'{t+210}.png'
            check((p/name).read_bytes() in rooms,'Unknown Dill room pose')
            with Image.open(DILL/name) as a, Image.open(p/name) as b:
                check(ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()==(85,84,91,91),
                      'Unexpected room change outside the torch')


def verify():
    """Return the usual Funds, save/load and forest report for the joined image."""
    previous=dill_checks.wallet()
    story,image=f.read('story'),f.read()
    check(r.sha((r.TEST/'fennel_input.lua').read_bytes())==
          '4a2e45f74a39fc07bc62c95c41cc40ced8903a0509841c1f2794d9f57dfe37de' and
          fennel_input.presses(story)==fennel_input.presses(image) and
          sum(bool(k) for k in fennel_input.presses(story).values())==48,
          'Changed event 842 controller inputs')
    _timing()
    _pictures()
    with patch.object(digits,'expected',_expected()):
        isolated=digits._verify_mesen((digits.ROOT/'before',STORY),story,torch=True,beam_check=_beam)
    with patch.object(digits,'expected',_expected()):
        result=thyme_checks.funds_on(f.FINAL,image,f.SHA,beam_check=_beam)
    check(dict(isolated,forest=8)==dict(previous,room_phases=13) and result==dict(previous,room_phases=14),
          'Different combined Funds outcome')
    return result
