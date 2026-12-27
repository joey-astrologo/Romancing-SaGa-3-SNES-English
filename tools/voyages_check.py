"""Read back the field records and compare the two menu and quest traces."""
from . import voyages as u, town_choices_check as town, field_samples, latin

REQUESTS={'job':'B4D','payment':'B4D 58E','lake':'B4D 58F 591 B39 B3A B3B','busy':'597',
          'theft':'5EA','palace':'5F8','return':'5FA','depths':'600 601',
          'recruit':'67C B39 B3A B3B','crew':'67C 67A','short':'763',
          'jackal':'67B 766 767','coral':'765 766 767','bune':'6E4',
          'guest':'6E4 6EF 6F0','gold':'6E4 6EF',
          **dict.fromkeys(('first','second','third','fourth'),'687')}
DELTAS={'job':[(0xf4c6,0,32)],'lake':[(0xf487,0,10),(0xf4d3,0,8),(0xf4e8,0,1)],
        'genbu':[(0xf46d,0,64),(0xf493,0,16),(0xf4e4,0,16)],'theft':[(0xf4b8,0,1)],
        'surfaced':[(0xf4b7,128,32)],'depths':[(0xf546,41,45)],
        'recruit':[(0xf48f,16,160),(0xf4d5,0,4)],
        'gold':[(0xf4b5,160,176)],'gift':[(0xf4b5,160,176)]}


def pictures():
    shots={}
    def panel(key,name,*parts):
        shots[key,name]=list(parts)
    def menu(key,x,lines,*other,number=1):
        panel(key,'menu'+(str(number) if number>1 else ''),*other,
              *((line,x,135+16*j) for j,line in enumerate(lines)))
    hello=((80581,16,31),(80595,16,47))
    for key in ('job','lake','payment'):
        panel(key,'page1',*hello)
    for key in ('job','lake'):
        menu(key,96,[80605,80607],*hello)
        panel(key,'page2',(80616,16,15))
        panel(key,'page3',(80616,16,15,2))
        menu(key,96,[80632,80634,80636],(80616,16,15,2),number=2)
        for j in (1,2):
            panel(key,'page'+str(j+3),(80648,16,15,j) if key=='job' else (80688,16,31,j))
    menu('job',96,[80657,80659],(80648,16,15,2),number=3)
    cost=(80671,96,135)
    panel('payment','page2',*hello,cost)
    panel('payment','page3',cost,(80674,16,31))
    panel('payment','end',cost,(80674,16,31,2))
    menu('ship',96,[80869,80871],(80862,16,31))
    panel('busy','end',(80862,16,31),(80906,96,135))
    panel('genbu','page1',(77162,16,15))
    panel('genbu','page2',(77162,16,15),(77173,96,135))
    panel('genbu','end',(77177,16,15),(77173,96,135))
    panel('theft','page1',(77245,16,15))
    for j in (1,2):
        panel('theft','page'+str(j+1),(77284,16,15,j))
        panel('theft','page'+str(j+3),(77284,16,15,2),(77302,16,135,j))
    panel('theft','end',(77311,16,15),(77302,16,135,2))
    panel('evacuated','page1',(77224,16,31))
    panel('evacuated','end',(77224,16,31,2))
    for key,position,options in [('island',77746,[77754,77758]),('mainland',77770,[77778,77782]),
                                 ('palace',77746,[77754,77815,77817]),('return',77770,[77778,77847,77849]),
                                 ('depths',77793,[77801,77803,77805])]:
        menu(key,64,options,(position,32,47))
    panel('depths','page2',(78116,32,47))
    for j,n in enumerate((78136,78154,78174)):
        menu('depths',64,[n+6,n+8],(n,32,47),number=j+2)
    panel('surfaced','end',(77882,64,135))
    menu('port',96,[78415,78419],(78410,16,31))
    menu('herman',96,[38281,38283],(38269,16,15))
    for j,key in enumerate(('first','second','third','fourth')):
        n=38578+30*j
        panel(key,'page1',(n,16,15))
        menu(key,96,[n+11,n+13],(38929,16,31) if j==3 else (n,16,15))
    panel('fourth','page2',(38668,16,15),(38921,16,135))
    panel('fourth','page3',(38929,16,31))
    for key in ('crew','recruit'):
        menu(key,64,[38545,38522])
    panel('crew','end',(38497,32,31))
    menu('short',64,[14758,14778])
    menu('coral',64,[14758,14762,14764])
    menu('jackal',64,[38545,38549,38551])
    for key,n,answer,variant in [('coral',14806,14812,1),('jackal',38506,38515,2)]:
        for j in (1,2):
            panel(key,'page'+str(j),(14817,16,15,j))
        panel(key,'page3',(n,16,15))
        panel(key,'end',(14833,64,135,variant),(14833,64,151,3),(answer,32,31))
    panel('jackal','page4',(38506,16,15,2))
    menu('gwain',64,[39316,39318,39320])
    menu('bune',64,[39346,39348,39350])
    panel('gwain','page1',(39306,56,15))
    panel('bune','page1',(39334,56,15))
    panel('warning','page1',(39527,56,15))
    panel('passage','page1',(39045,56,55))
    for key in ('guest','gold'):
        panel(key,'page1',(39334,56,15))
        panel(key,'page2',(39787,64,39))
    panel('guest','end',(39804,64,39))
    panel('gold','page3',(39792,64,39))
    for key in ('gold','gift'):
        panel(key,'end',(39797,56,15))
    panel('gift','page1',(39787,16,15))
    panel('gift','page2',(39792,16,15))
    return shots


def verify(cart,groups):
    lines,data=town.directory(cart,groups)
    original={k:REQUESTS[k]+' BB6' for k in ('jackal','coral')}
    return field_samples.verify(u,cart,lines,data,pictures(),REQUESTS,DELTAS,
                                original=original,waits={'depths':8})
