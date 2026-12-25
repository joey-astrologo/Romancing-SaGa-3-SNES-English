"""Build Clove from Nutmeg with independent controls for the door, shop and forge."""
from . import nutmeg as n, pidona_muse as door, nutmeg_forge as forge
from .remaster import check

shop=forge.shop
r,s=n.r,n.s
ROOT=r.WORK/'clove/trial'


def images():
    base=n.read()
    stats=shop.apply(base)
    check(r.sha(stats)==forge.joined.SHA,'Different shop parent')
    joined=forge.apply(stats)
    check(r.sha(joined)==forge.SHA,'Different forge parent')
    whole=door.build(base)
    check(r.sha(whole)==door.SHA,'Different door parent')
    changes={'shop':shop.edits(base),'forge':forge.edits(stats),
             'door':[(a,whole[a:b]) for a,b in door.AREAS]}
    join=s.redwood.yew.join
    check(join(base,base,changes['door'])==whole,'Incomplete door allocations')
    edits=sum(changes.values(),[])
    trial=join(base,base,edits)
    check(join(joined,base,changes['door'])==join(shop.apply(whole),stats,changes['forge'])==trial,
          'Layer order changes Clove')
    files={'test':trial}
    for key in changes:
        control=join(base,base,[e for k,layer in changes.items() if key!=k for e in layer])
        check(join(control,base,changes[key])==trial,'Broken Clove control')
        files['no-'+key]=control
    for key in ('menu','battle'):
        files['no-'+key]=join(n.read('no-'+key),base,edits)
    check(files['no-door']==joined,'Wrong shop+forge control')
    return files


def prepare(root=ROOT):
    group=restored() if root==FINAL else images()
    root.mkdir(parents=True,exist_ok=True)
    for key,data in group.items():
        path=root/(key+'.sfc')
        if not path.exists():
            with path.open('xb') as f:
                f.write(data)
        check(path.read_bytes()==data,'Different file at '+str(path))
    return {k:r.sha(v) for k,v in group.items()}


def scenes(base):
    town=n.scenes(base)
    info=door.compile_event(n.read())
    check(set(town['bits']).isdisjoint(info['marks']) and set(town['bits'])|set(info['marks'])==set(info['bits'])
          and set(info['events'])=={0x531} and 0x531 not in town['events'],'Wrong door migration')
    town['bits']=info['bits']
    town['events'].update(info['events'])
    town['marks'].extend(info['marks'])
    check(len(town['events'])==52 and len(town['bits'])==2901,'Incomplete Clove routing')
    return town


DIGESTS={'test': 'd2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052',
         'no-shop': '2159bbd1fe36239fe25d992fb3345ba21cb04ff9b1df032ee9aef7161fc4bb10',
         'no-forge': '67b2b6c90c4cc7445587f1c714f6b2120424515510e916fb1c580216c51986c4',
         'no-door': 'a811cdbef58d018ed194c17165608144b0062d24e2f19449838cd41ec1cab2da',
         'no-menu': 'e1199586dceda948aa9847e471c7e5ceabb27e3f13527ad6e771c519dec3d860',
         'no-battle': '5fac5e51de5287b0cf2d3b5772d564a5a478fef0343baf01aced9302804938e5'}
SHA=DIGESTS['test']


def read(key='test',root=ROOT):
    data=(root/(key+'.sfc')).read_bytes()
    check(r.sha(data)==(FINAL_DIGESTS if root==FINAL else FIRST_DIGESTS if root==MATCHED else DIGESTS)[key],'Unexpected Clove cartridge')
    return data


MATCHED=ROOT.parent/'matched'
FINAL=ROOT.parent/'snow'
RESTORED='5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b'
FIRST_FIX='a2ad8904af0aa32683b70ef5b1b079c145e412ea90a6d22931fc977d573ad64f'


def restored():
    from . import clove_impale
    group=images()
    check({k:r.sha(v) for k,v in group.items()}==DIGESTS,'Wrong Clove parents')
    result={k:clove_impale.snow(v) if k!='no-battle' else v for k,v in group.items()}
    check(r.sha(result['test'])==RESTORED,'Wrong corrected image')
    return result


FIRST_DIGESTS={'test': 'a2ad8904af0aa32683b70ef5b1b079c145e412ea90a6d22931fc977d573ad64f',
               'no-shop': '4a5ebb2914df34048c891797192164b47ea2ae139e1537a094278bd47585dbac',
               'no-forge': '1297ab72a59a52be4a64889b7a6761e0a060e6d81f21e3eb87c7697a54e6b019',
               'no-door': 'd785c08ce60aab24a9caf0f8396afb8d131256218d0de7366b5259610f933b2e',
               'no-menu': 'ab5f4c877379deb70fdd7a8e2d2d1244e1420ccb0f8f31e56bdfc4f114b71c19',
               'no-battle': '5fac5e51de5287b0cf2d3b5772d564a5a478fef0343baf01aced9302804938e5'}


FINAL_DIGESTS={'test': '5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b',
               'no-shop': '75d904638122a2317b54d0dbfbe2ee8340e215687a160f47963d5222d6a7df63',
               'no-forge': 'ac1cd0cb972c24720b30aa7a77eb104612920e3d9e5ebaf73540d7835496f013',
               'no-door': '0077d4f4ff6a0ed8b9d08cbb09734acc5e5ea57c363cad5698b64f19327dea71',
               'no-menu': 'f32e06a68fb3d8751cca9ee235e903fc32391e73b7372910c3e092b46cf924a1',
               'no-battle': '5fac5e51de5287b0cf2d3b5772d564a5a478fef0343baf01aced9302804938e5'}
