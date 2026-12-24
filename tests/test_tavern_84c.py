"""Steam dialogue, conditional names and marker coverage at the Sinon tavern."""
import struct
import unittest
from unittest.mock import patch

from tools import tavern_84c_forest as forest
from tools import camp_elm, elm_build, help_merge, juniper_names, juniper_tavern, rowan_build, tavern_84c as t


class TavernArrival(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row=rowan_build.build()
        cls.parent=juniper_tavern.expanded(cls.row)
        cls.info=t.compile_events(cls.parent)
        cls.image=t.build(cls.parent)

    def test_steam(self):
        db=t.source()
        self.assertEqual(len(t.SPEECH),47)
        self.assertEqual(set(db)-t.SPEECH.keys(),{60374,60377,60552,60555,60568,60572,60591,60596})
        self.assertEqual(db[60374]+db[60377],[])
        self.assertEqual(t.pages(db,60052),[("Someone... Please! I need...a horse!",[],True)])
        self.assertEqual(t.pages(db,60562),[("Ellen. Ellen Carson.",[1,1],True)])
        self.assertEqual(t.pages(db,60562,True),[("Ellen.",[1],True)])
        for line in t.SPEECH:
            for player in ([False,True] if line in t.GATES else [False]):
                expected=t.pages(db,line,player)
                for (rows,keys,wait),page in zip(t.layout(db,line,player),expected):
                    self.assertEqual((" ".join(rows),keys,wait),page)
                    self.assertLessEqual(len(rows),4 if line in t.WIDE else 3)
                    self.assertTrue(all(t.batch.width(s)<=(208 if line in t.WIDE else 128) for s in rows))
        with patch.object(t,"SOURCE","changed"),self.assertRaises(ValueError):
            t.source()

    def test_programs(self):
        self.assertEqual(self.info["events"],{0x84c:(0x530000,0x53161f),0x84d:(0x53161f,0x53173d)})
        self.assertEqual(t.r.sha(self.info["data"]),"110a93868a67aa100cab011ef7a08a36b9f312078d9163a101babe873dc96131")
        self.assertEqual(t.r.sha(self.image),t.TRIAL)
        native=set(range(0x3c1c67,0x3c2411))
        translated={0x3c0000+p for a,b in t.SPEECH.values() for p in range(a,b)}
        self.assertEqual(native-translated,{p for a,b,_ in self.info["records"] for p in range(a,b)})
        for a,b,pc in self.info["records"]:
            self.assertEqual(self.image[pc:pc+b-a],self.parent[a:b])
        for event,(lo,hi) in self.info["events"].items():
            pos=t.directory_trial.TABLE+t.event_direct.SLOT.size*event
            self.assertEqual(t.event_direct.SLOT.unpack_from(self.image,pos),(lo&65535,0x53,hi&65535))
        self.assertEqual({p+t.START for p in range(32768) if self.image[t.BITMAP+p//8]&(1<<(p%8))},self.info["bits"])
        self.assertEqual(self.image[0x541000:0x542000],bytes(4096))
        self.assertEqual(len(self.info["bits"]),1068)
        self.assertEqual(self.image[0x2254:0x2267],self.parent[0x2254:0x2267])
        for p in (0xffdc,0x40ffdc):
            self.assertEqual(struct.unpack_from("<HH",self.image,p),(65535^(sum(self.image)&65535),sum(self.image)&65535))
        with self.assertRaises(ValueError):
            t.build(self.image)

    def test_branches(self):
        visited=set()
        for hero,text in t.cases():
            active=t.expected(self.info,hero,text)
            visited.update(active)
            views=list(t.views(self.info,hero,text))
            self.assertEqual(len(views),61)
            self.assertEqual(views[-1][0],60703 if hero=="monika" else 60682)
            self.assertTrue(all(self.image[pc]==0x2c for _,_,pc,_ in views))
            lines={n:" ".join(rs) for n,_,_,rs in views}
            who=text or hero.title()
            self.assertEqual(lines[60548],"I'm "+who+"." if hero=="julian" else "Julian Nord.")
            self.assertEqual(lines[60562],who+"." if hero=="ellen" else "Ellen. Ellen Carson.")
            self.assertEqual(lines[60585],"I'm "+who+"." if hero=="thomas" else "I'm Thomas. Thomas Bent.")
            self.assertEqual(lines[60379],(who if hero=="thomas" else "Tom")+"! I knew I could count on you!")
        self.assertTrue(self.info["bits"]<=visited)
        self.assertTrue(self.info["edits"].keys()<=visited)
        self.assertTrue({pc for n,b,pc,k in self.info["live"]}<=visited)
        for n,(actor,start,long,short,stop) in self.info["choices"].items():
            self.assertEqual(self.image[start:start+5],bytes([0x4f,0x5c,actor,long-start-5,short-start-5]))
            self.assertEqual(self.image[long-2:long],bytes([0x4e,stop-long]))
            if short!=long:
                self.assertEqual(self.image[short-2:short],bytes([0x4e,stop-short]))

    def test_watch_guards(self):
        for address in (0xfee0,0x40fee0,0x3bee,0x403bee,0x3c1c67,0x426000):
            cart=bytearray(self.parent)
            cart[address:address+2]=bytes.fromhex("4f5c")
            with self.assertRaises(ValueError):
                t.stock_guard(cart)
        self.assertEqual(self.image[0xfee0:0xfee4],bytes.fromhex("5c002254"))
        self.assertEqual(self.image[0x40fee0:0x40fee4],b"\xff"*4)
        self.assertEqual(self.image[0x3bee:0x3bf0],bytes.fromhex("e0fe"))
        self.assertIn(bytes.fromhex("5c8c1cc0"),self.image[0x542200:0x542300])

    def test_elm_timing(self):
        base=elm_build.combine(self.parent)
        trial=t.build(base)
        slow=t.build(base,forest=False)
        self.assertEqual(t.r.sha(slow),forest.SLOW)
        self.assertEqual(t.r.sha(trial),forest.CURRENT)
        self.assertEqual(slow[0x530000:0x538000],trial[0x530000:0x538000])
        self.assertEqual(slow[0x542300:],trial[0x542300:])
        self.assertEqual(trial[0x542210:0x54221e],bytes.fromhex("c904d00adafa")+b"\xea"*8)
        self.assertEqual(t.r.sha(t.build(self.parent,forest=False)),t.TRIAL)

    def test_pager_siblings(self):
        elm=elm_build.combine(self.parent)
        pager=help_merge.attach(elm,self.row[1])
        self.assertEqual(t.r.sha(pager),t.PAGER)
        before=t.build(elm)
        after=t.build_pager(pager)
        self.assertEqual(t.r.sha(after),forest.PAGER_CURRENT)
        for start,end in ((0,0xffdc),(0xffe0,0x40ffdc),(0x40ffe0,0x800000)):
            def delta(a,b):
                return int.from_bytes(a[start:end],"little") ^ int.from_bytes(b[start:end],"little")
            self.assertEqual(delta(elm,before),delta(pager,after))
        for pos in (0xffdc,0x40ffdc):
            total=sum(after)&65535
            self.assertEqual(struct.unpack_from("<HH",after,pos),(total^65535,total))
        for sibling in (elm,after,help_merge._layout(elm,self.row[1])):
            with self.assertRaises(ValueError):
                t.build_pager(sibling)

    def test_forest_keeps_rng_and_combat_bytes(self):
        # Sparse records exercise the relocation exceptions without loading
        # an emulator or relying on files from a previous run.
        class Samples:
            def __init__(self,trial=False,corrupt=None):
                self.trial=trial
                self.corrupt=corrupt
            def __len__(self):
                return (28600-3300)*2710
            def __getitem__(self,span):
                t=span.start//2710+3300
                data=bytearray(2710)
                if t<10602:
                    addr=bytes.fromhex("1d16531f16" if self.trial else "a06942a269")
                    data[1282:1287]=addr
                    if t>=7702:
                        data[1295:1300]=addr
                        data[1295]+=min(2,t-7702)
                if t==14549 and self.corrupt is not None:
                    data[self.corrupt]^=1
                return data
        forest.compare(Samples(),Samples(True),"khalid")
        for offset in (0x30d,1280,1282,1295,1300,1302,2709):
            with self.assertRaises(ValueError):
                forest.compare(Samples(),Samples(True,offset),"khalid")

    def test_keyboard(self):
        self.assertEqual(t.r.sha(t.assemble(self.info)),"4acfe54924f85bb59936976cb24ef2d3ac4a8507afc5f01fdc411ae45c33762d")
        self.assertEqual(t.r.sha(self.info["masks"]),"45d8e6b8e37068136dd6dd162489131662312f8e7650122fdf9f1e78e8b76bfa")
        for p,delta,mask in struct.iter_unpack("<HhH",self.info["offsets"]):
            self.assertIn(t.START+p-2,self.info["edits"])
            self.assertTrue(-16<=delta<16)
            self.assertEqual(mask==0,delta<0)
        self.assertEqual(self.image[0x4510b4:0x4510b8],bytes.fromhex("5c002354"))
        for base in (self.parent,camp_elm.build(self.parent)):
            parent=juniper_names.install(base,align=True)
            image=t.build(parent)
            self.assertEqual(image[0x455047:0x45504b],bytes.fromhex("5c002354"))
            self.assertEqual(image[0x6a26a:0x6a26f],parent[0x6a26a:0x6a26f])
            self.assertEqual(image[0x530000:0x538000],self.image[0x530000:0x538000])


if __name__=="__main__":
    unittest.main()
