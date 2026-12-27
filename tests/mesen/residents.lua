-- Enter a field conversation where Julian's first line normally starts.
-- Only the initial state is supplied. The original interpreter handles branches,
-- quest flags, waits, text windows and closing the conversation.
return function(root,hook,entry,read,word,fail,tick)
local id=tonumber(os.getenv('RS_EVENT'),16)
local start=tonumber(os.getenv('RS_NATIVE'),16)
local finish=tonumber(os.getenv('RS_END'),16)
local warp,n,stop,page=false,0,nil,0
local stock=os.getenv('RS_TOWN_STOCK')
local shots,press={},{}
local beats=os.getenv('RS_TOWN_TIMED') and 0
local scroll=os.getenv('RS_TOWN_SCROLL') and 0
local item=os.getenv('RS_TOWN_ITEM')
local last
local pick=tonumber(os.getenv('RS_TOWN_PICK'))
local boundary=tonumber(os.getenv('RS_TOWN_LAST') or '',16)
local following=tonumber(os.getenv('RS_TOWN_NEXT') or '',16)
local menus=0
local picks={}
for v in (os.getenv('RS_TOWN_PATH') or ''):gmatch('%d+') do picks[#picks+1]=tonumber(v) end
local function tap(at,key)
    for f=at,at+2 do press[f]=key end
end
local function put(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
local function flag(i,v)
    local p=0xf46a+i//2
    local old=read(p)
    put(p,i%2==0 and v*16+old%16 or old-old%16+v)
end
local function state()
    local out={}
    for i=0xf46a,0xf569 do out[#out+1]=string.format('%02x',read(i)) end
    return table.concat(out)
end
local function bus(a) return emu.read(a,emu.memType.snesMemory,false) end
local moses=os.getenv('RS_TOWN_MOSES')
local duke=os.getenv('RS_TOWN_DUKE')
local wallet=os.getenv('RS_TOWN_WALLET')
local east=os.getenv('RS_TOWN_EAST')
local epilogue=os.getenv('RS_TOWN_EPILOGUE')
local abyss=os.getenv('RS_TOWN_ABYSS')
local kyrdlund=os.getenv('RS_TOWN_KYRDLUND')
local paul=os.getenv('RS_TOWN_PAUL')
local visit=os.getenv('RS_TOWN_VISIT')
local ruins=os.getenv('RS_TOWN_RUINS')
local wonders=os.getenv('RS_TOWN_WONDERS')
local ake=os.getenv('RS_TOWN_AKE')
local tower=os.getenv('RS_TOWN_TOWER')
local campaign=os.getenv('RS_TOWN_CAMPAIGN')
local scrolls=os.getenv('RS_TOWN_SCROLLS')
local frost=os.getenv('RS_TOWN_FROST')
local village=tonumber(os.getenv('RS_TOWN_VILLAGE') or '')
local finale=os.getenv('RS_TOWN_FINALE')
local cards=0
local hoard=tonumber(os.getenv('RS_TOWN_HOARD') or '')
local roll=tonumber(os.getenv('RS_TOWN_ROLL') or '')
local transfer=os.getenv('RS_TOWN_TRANSFER')
if transfer then
    assert(id==0x756 and (transfer=='stow' or transfer=='full'))
    dofile(assert(os.getenv('RS_PARTY')))(id,transfer,hook,read,word,entry,function() end)
end
local huang=os.getenv('RS_TOWN_HUANG')
if huang and (id==0xa14 or id==0xa12) then
    -- Supply map 1BF's local jump table, as in original-map.lua.
    local jumped=false
    hook(0xc0c1df,function()
        if jumped then return end
        assert(word(0xd0a7)==0x25f and read(0x2a)==0xf8 and word(0x28)==0xc0a4)
        put(0x28,0xe0) put(0x29,0x8f)
        jumped=true
    end)
end
local roster=os.getenv('RS_TOWN_ROSTER')
local function members()
    local data={}
    for i=0,5 do
        local a=0xf000+i*128
        data[#data+1]=string.format('%02X%02X',read(a),read(a+1))
    end
    entry('members',read(0xf319)..' '..table.concat(data,' '))
end
local function account()
    local data={}
    for j=0xf31a,0xf469 do data[#data+1]=string.format('%02x',read(j)) end
    entry('account',table.concat(data))
end
if os.getenv('RS_TOWN_SEAHAWK') then
    -- Run local jump 5 using Yarmouth's entrance table. Julian's opening
    -- map has an unrelated jump at the same index.
    local jumped=false
    local function door()
        if warp and not jumped then
            assert(id==0x634 or id==0x635)
            assert(read(0x2a)==0xf8 and word(0x28)==0xb916)
            entry('table',string.format('%02x%04x',read(0x2a),word(0x28)))
            put(0x28,0x61) put(0x29,0x4e)
            jumped=true
        end
    end
    hook(0xc0c18e,door)
    hook(0xc0c205,door)
    hook(0xc0c22b,function()
        if jumped then entry('door',string.format('%04X',word(0x2b))) end
    end)
end
hook(0xc01b4c,function()
    if warp and not stop then entry('request',string.format('%03X',word(0x8d))) end
end)
hook(0xc01bc6,function()
    if stop then return end
    if not warp and word(0x78)==(stock and 0x142e or 0xe0f5) and read(0x7a)==0xfc then
        local slot=0x410000+5*id
        for i,v in ipairs({start,start>>8,start>>16,finish,finish>>8}) do
            put(0x77+i,(stock or bus(slot+2)==0) and v or bus(slot+i-1))
        end
        if os.getenv('RS_TOWN_RETREAT') then
            assert(id==0x3b)
            local pc=read(0x7a)*65536+word(0x78)
            -- Start after the fight. Keep the original retreat flag test.
            assert(bus(pc+79)==0x33 and bus(pc+80)==0xad and bus(pc+81)==0x77)
            put(0x78,pc+79) put(0x79,(pc+79)>>8)
        end
        if os.getenv('RS_TOWN_THEFT') then
            assert(id==0xb59 and word(0x78)==0x5200 and read(0x7a)==0x55 and word(0x7b)==0x5b6f)
            assert(bus(0x555851)==0x33 and bus(0x555852)==0x36)
            -- Enter the last role test before Katarina's scene.
            put(0x78,0x51) put(0x79,0x58)
        end
        put(0xd51b,id) put(0xd51c,id>>8)
        if finale then
            local slot=tonumber(os.getenv('RS_TOWN_MEMBER'))
            local nameid=tonumber(os.getenv('RS_TOWN_ID'))
            local base=0xf000+slot*128
            if id==0xaf0 then
                put(0xef20,0x19) put(0xef21,0xf3)
                if finale=='sarah' then
                    -- Start after the first panel in the pair.
                    local pc=word(0x78)
                    local bank=read(0x7a)*65536
                    while pc<word(0x7b) and not (bus(bank+pc)==0x40 and bus(bank+pc+1)==0 and bus(bank+pc+2)==9) do pc=pc+1 end
                    assert(pc<word(0x7b))
                    put(0x78,pc) put(0x79,pc>>8)
                end
            else
                put(base,nameid) put(base+1,nameid==34 and 18 or nameid)
            end
            put(0xef22,0x10) put(0xef23,0xef)
            put(0xef10,base) put(0xef11,base>>8)
            local vals={999,80,71,50,40,33,18,3,29,0,0,0,25,0}
            if finale=='sparse' then vals={90,0,0,0,0,0,0,0,0,0,0,0,0,1} end
            if finale=='maximum' then vals={999,250,250,50,50,50,50,50,50,50,50,50,50,50} end
            if finale=='wide' then vals={7,1,2,3,4,5,6,7,0,9,0,0,0,15} end
            for j,value in ipairs(vals) do
                local at=base+(j==1 and 0x16 or j==2 and 0x1b or j==3 and 0x1d or 0x21+j)
                put(at,value)
                if j==1 then put(at+1,value>>8) end
            end
            entry('fixture',string.format('%04X %d',base,nameid))
        end
        if village then
            assert(id==1 or id==0xae)
            put(0xd2f2,id==1 and 19 or 60)
            entry('place',read(0xd2f2))
        end
        if id==0x5d8 then flag(0x97,2) end
        if id==0xef then flag(0x4e,1) end
        if id==0x6b1 then flag(0x8a,1) end
        if os.getenv('RS_TOWN_GWAYNE') then
            assert(id==0x6e7)
            put(0xf025,40)
            entry('skill',read(0xf025))
        end
        for index,value in (os.getenv('RS_TOWN_FLAGS') or ''):gmatch('(%x+)=(%x+)') do
            flag(tonumber(index,16),tonumber(value,16))
        end
        if pick and id==0x41b then put(0xf319,1) end
        if os.getenv('RS_TOWN_PARTY') then put(0xf319,tonumber(os.getenv('RS_TOWN_PARTY'))) end
        local name=os.getenv('RS_TOWN_NAME')
        if name then
            local leader=tonumber(os.getenv('RS_TOWN_LEADER'))
            if leader then
                put(0xf000,leader)
                if epilogue~='marriage' then flag(0x30,0) end
                flag(0x30+leader,12)
                entry('leader',read(0xf000))
            end
            for i=1,8 do put(0xf2ff+i,tonumber(name:sub(2*i-1,2*i),16)) end
            entry('name',name)
        end
        if item then
            put(0xf32a,tonumber(item,16)) put(0xf32b,1)
            entry('item',word(0xf32a))
        end
        if wallet then
            local savings=tonumber(os.getenv('RS_TOWN_SAVINGS'))
            put(0xf31a,tonumber(wallet)) put(0xf31b,tonumber(wallet)>>8)
            for j=0,3 do put(0xf31c+j,savings>>(8*j)) end
            if item then put(0xf36a+tonumber(item,16),1) end
            if os.getenv('RS_TOWN_FULL') then
                for j=1,32 do
                    put(0xf328+2*j,j) put(0xf329+2*j,1) put(0xf36a+j,1)
                end
            end
            if hoard then
                assert(id==0x801 or id==0x802 or id==0x451 or id==0xf8 or id==0x695)
                put(0xef00,254)
                put(0xf509,0)
                for j=0,2 do put(0xef01+j,hoard>>(8*j)) end
                if os.getenv('RS_TOWN_COUNT') then
                    put(0xf32a,hoard) put(0xf32b,tonumber(os.getenv('RS_TOWN_COUNT')))
                end
                entry('reward',read(0xef00)..' '..(word(0xef01)+65536*read(0xef03)))
            end
            if frost=='cap' then
                assert(id==0x4e6)
                put(0xf32a,0x4f) put(0xf32b,99)
            end
            if ake=='full' then
                assert(id==0x6b3 and read(0xf32a)==1 and read(0xf368)==32)
                put(0xf32a,0xfe) put(0xf36b,0) put(0xf468,1)
            end
            account()
        end
        if roster then
            local count=read(0xf319)
            assert((id==0xa1a or id==0xb2d or id==0xa17 or id==0x70e or id==0x70f
                or tower and (id==0x5c or id==0x5d or id==0x5f)) and #roster==4*count and count<=6)
            for i=count-1,0,-1 do
                local a=0xf000+i*128
                local pos=i*4+1
                for j=0,127 do put(a+j,read(0xf000+j)) end
                put(a,tonumber(roster:sub(pos,pos+1),16))
                put(a+1,tonumber(roster:sub(pos+2,pos+3),16))
                if i>0 then flag(0x30+read(a+1),10) end
            end
            members()
            account()
        end
        if east then
            if east=='party' then
                -- Three valid party IDs and two distinct magic levels for D4.
                put(0xf080,1) put(0xf100,2)
                put(0xf09c,8) put(0xf11c,3)
                flag(0x31,10) flag(0x32,10)
            elseif east=='restore' then
                put(0xf4a5,1)
                flag(0x31,0)
            end
            account()
        end
        entry('depth',read(0x77))
        warp=true
        entry('start',state())
    end
    if not warp then return end
    local pc=read(0x7a)*65536+word(0x78)
    local cmd=bus(pc)
    if os.getenv('RS_TOWN_SMITH') and (cmd==0x45 or cmd==0x3a or cmd==0x09 or cmd==0x26) then
        entry('vars',string.format('%06X %02X %02X %02X %02X %02X %02X',pc,bus(pc+1),bus(pc+2),
            read(0xef00),read(0xef01),read(0xef20),read(0xef21)))
    end
    if abyss then
        assert(id==0xa20)
        if cmd==0x10 and bus(pc+1)==0 then
            -- The opening map has a different local door. Start immediately
            -- after the jump. Leave the A20/A22 story choice live.
            assert(bus(pc+2)==0x33 and bus(pc+3)==0x8c)
            entry('op',string.format('%06X %02X',pc,cmd))
            pc=pc+2
            put(0x78,pc) put(0x79,pc>>8) put(0x7a,pc>>16)
            entry('door','1000')
            cmd=bus(pc)
        end
        if cmd==0x45 and bus(pc+1)==0 then
            -- Supply the single-member predicate on both cartridges.
            if abyss=='solo' then put(0xef00,0x19) put(0xef01,0xf3) end
            entry('count',string.format('%04X %d',word(0xef00),read(word(0xef00))))
        end
    end
    if duke and id==0x5cc then
        if pc==0xfb984d or pc==0xfb9939 then
            local bag={}
            for i=0xf32a,0xf469 do bag[#bag+1]=string.format('%02x',read(i)) end
            entry('bag',table.concat(bag))
        end
        if cmd==0x45 and bus(pc+1)==0 and bus(pc+2)==1 then
            -- The original comparison uses the pointer in EF00. Exercise
            -- both outcomes without changing any party members.
            if duke=='singular' then put(0xef00,0x19) put(0xef01,0xf3) end
            entry('plural',string.format('%04X %d',word(0xef00),read(word(0xef00))))
        end
    end
    if east and id==0xe6 and cmd==0x33 and bus(pc+1)==0xa4 then
        -- Resume after the Zelnam fight at the original story branch.
        entry('op',string.format('%06X %02X',pc,cmd))
        local skip=tonumber(east)
        assert(skip and skip>0)
        pc=pc+skip
        assert(bus(pc)==0x33 and bus(pc+1)==0x8c and bus(pc+2)==0x5f)
        put(0x78,pc) put(0x79,pc>>8) put(0x7a,pc>>16)
        entry('resume',skip)
        cmd=bus(pc)
    end
    if roll and cmd==0x4f and bus(pc+1)==0x23 then
        assert(id==0x8be and bus(pc+2)==0x10 and bus(pc+3)==0x11 and bus(pc+4)==0x12)
        assert(roll>=-1 and roll<=7 and read(0xef11)==8)
        -- Keep the game's multiplication, addition, lookup and party join.
        if roll>=0 then put(0xef10,28+roll*32) end
        entry('draw',read(0xef10))
    end
    if roll and cmd==0x0b and bus(pc+1)==0x39 then
        entry('slot',read(0xef00))
    end
    if frost or scrolls or campaign or tower or ake or wonders or ruins or moses or wallet or kyrdlund or paul or visit or huang and id==0xa14 then
        -- The opening room has neither the Moses map nor the actors for
        -- battles. Resume at the verified continuation in the same event.
        local signature
        if frost=='return' and id==0x6e6 and cmd==0x19 then
            -- Only the battle transition and the calls that run it.
            signature='191a0b420b45'
        elseif scrolls and (id==0x997 or id==0x999) and cmd==0x10 then
            -- Skip only the arrival fade in the town fixture.
            signature='1000'
        elseif scrolls and id==0xae0 and cmd==0x11 then
            assert(bus(pc+1)==0x8c or bus(pc+1)==0x8a)
            signature=string.format('11%02x',bus(pc+1))
        elseif scrolls and (id==0x768 or id==0x769) and cmd==0x4f and bus(pc+1)==0x34 then
            -- Skip the dream-map actors. The original party gates still run.
            signature=id==0x768 and '4f340f4001804f28000100172c480003815d0017204101530017202b10410148001720480003804a001720'
                or '4f34104001804f28000100172c400082333faa4e0340008141015d0017204101520017202b10410148001720480003804b001720'
        elseif campaign and cmd==0x11 then
            local transfers={[0xab3]=0x32,[0xab8]=0x32,[0xabb]=0x75,[0xac0]=0xa5,[0xade]=0xc9,[0xadf]=0xc9,
                [0xac9]=0x17,[0xaca]=0x17,[0xabd]=0x17,[0xab6]=0x17}
            assert(transfers[id]==bus(pc+1))
            signature=string.format('11%02x',transfers[id])
        elseif campaign and cmd==9 and bus(pc+1)==0x60 then
            -- Supply the post-battle flag, keeping the real result branch.
            local battle=({[0xab6]='0f',[0xabd]='0e',[0xac9]='1b'})[id]
            assert(battle)
            signature='096015'..battle..'0b40'
        elseif tower and id==0x5f and cmd==0x10 and bus(pc+1)==1 then
            -- Keep the second member lookup and selection of their title.
            signature='100133ce994e022e2e411019f34510012e2e36ce0a480003805d0217202b301e5d48000455450c00172e172e172e172e172e172e480003815d0217200b4c0b4c0b4c0b4c0b4c480003804a0017202b0841015c0017202b1041016c00172041014e0017202b084101500017202b0841015e0017204101920117202b3041014a001720'
        elseif tower and id==0x57 and cmd==0x11 then
            -- The fixture lacks the tower map and its entrance animation.
            signature='119f48000300010017204f550017204f550017204f5500172048000380590217202bff2b20170441008000172f2b10'
        elseif tower and id==0x6a and cmd==0x1e and bus(pc+1)==0x46 then
            -- Enter the victory path before the CE update and item grants.
            signature='1e461738006b3570813571814f1f3a4119770b420b45'
        elseif ake and (id==0x70e or id==0x70f) and cmd==0x11 then
            signature=id==0x70e and '1193' or '1192'
            assert(bus(pc+2)==0x33 and bus(pc+3)==0x42)
        elseif wonders and cmd==0x11 and id==0x8ee then
            signature='11d3'
            assert(bus(pc+2)==0x4b and bus(pc+3)==1)
        elseif wonders and cmd==0x10 and (id==0x8f1 or id==0x8f2) then
            -- These two tents have different door tables on the actual map.
            signature=id==0x8f1 and '1000' or '1001'
            assert(bus(pc+2)==(id==0x8f1 and 0x36 or 0x4b))
        elseif ruins and id==0x581 and cmd==0x11 then
            -- Keep the opening room after the Alloces fight.
            signature='1157'
            assert(bus(pc+2)==0x48 and bus(pc+3)==0)
        elseif ruins and (id==0x99 or id==0x9a) and cmd==0x10 then
            -- The map-specific inn door is absent in the opening room.
            signature='1000'
            assert(bus(pc+2)==0x4b and bus(pc+3)==0)
        elseif visit and id==0x424 and cmd==0x11 then
            -- Stay on the fixture map for the Duke's audience.
            signature=bus(pc+1)==0x2e and '112e' or '112d'
            assert(bus(pc+2)==(signature=='112e' and 0x48 or 0x4f))
        elseif paul and id==0x41 and cmd==0x11 then
            signature='1140'
            assert(bus(pc+2)==0x48 and bus(pc+3)==0)
        elseif paul and id==0x49 and cmd==0x10 then
            signature='1002'
            assert(bus(pc+2)==0x33 and bus(pc+3)==0x3c)
        elseif kyrdlund=='nina' and id==0x19 and cmd==0x4f and bus(pc+1)==9 then
            -- Supply the result in flag 72. Keep the retreat and victory
            -- tests, local quest updates and Nina's scene in the game.
            signature='4f09104e1a022b4048000380670017202b4035708117382b084f0ff04e024e0419094e0219080b450b424f3a'
        elseif kyrdlund=='nina' and id==0x19 and cmd==0x10 and bus(pc+1)==1 then
            signature='1001'
            assert(bus(pc+2)==0x35 and bus(pc+3)==0xb6)
        elseif kyrdlund=='nina' and id==0xe and cmd==0x10 then
            signature='1002'
            assert(bus(pc+2)==0x4b and bus(pc+3)==2)
        elseif kyrdlund and cmd==0x10 then
            -- The cave exits have different destinations in the opening
            -- room. Leave the door flags and Paul tests to the interpreter.
            assert(id==0x1c or id==0x1f or (id==0x19 and kyrdlund=='nina'))
            signature=id==0x1f and '1001' or '1002'
            assert(bus(pc+2)==0x48 and bus(pc+3)==0)
        elseif huang and cmd==0x4f and bus(pc+1)==0x1f then
            -- Take the victory continuation, with no battle in this fixture.
            signature='4f1f3a391e6417382b101947410150f54f2e01014f1f3a4d36710035700e0b413372124f0b4f4f0b474f3a480003004a0017204f0c'
        elseif wallet and (id==0x2f or id==0x71d) and cmd==0x48 and bus(pc+1)==0 then
            -- No army map in the opening room. Skip just the map transition
            -- and battle, leaving both payouts and the outcome branch live.
            signature=(id==0x2f and '4800034ec9fa' or '4800034dc9fa')
                ..'4f450001480003000f134f45000115'..(id==0x2f and '06' or '07')
                ..'0b404f3a17054b03410080ff172f'
        elseif wallet and id==0x88e and cmd==0x1b then
            assert(bus(pc+1)==4 and word(0xf31a)==2000)
            entry('shop',4)
            for j,key in ipairs({'a','a','a','b','b','b'}) do
                shots[n+90*j+12]='shop'..j
                tap(n+90*j+30,key)
            end
        elseif cmd==0x19 and (id==0x63d or id==0x64d or id==0x65f) then
            signature=id==0x65f and '19280b420b413372124f0b4f4f0b4748000304690017201d13'
                or (id==0x63d and '1921' or '1925')..'0b420b413372124f0b4f4f0b474f3a3372334e024e0310022e'
        elseif cmd==0x10 and (id==0x64d and bus(pc+1)==1 or id==0x65f and bus(pc+1)==3) then
            signature=id==0x64d and '1001' or '1003'
        end
        if signature then
            entry('op',string.format('%06X %02X',pc,cmd))
            entry('fixture',signature)
            for byte in signature:gmatch('%x%x') do
                assert(bus(pc)==tonumber(byte,16))
                pc=pc+1
            end
            put(0x78,pc) put(0x79,pc>>8) put(0x7a,pc>>16)
            cmd=bus(pc)
        end
    end
    if os.getenv('RS_TOWN_PAY') and cmd==0x48 and bus(pc+1)==1 and bus(pc+2)==3 then
        entry('offer',bus(pc+3)+256*bus(pc+4)+65536*bus(pc+5))
    end
    last=(wallet and id==0x88e and cmd==0x1b) and n+570 or n
    entry('op',string.format('%06X %02X',pc,cmd))
    if scroll and page==0 and cmd==0x24 then
        scroll=scroll+1
        shots[n+5]='line'..scroll
        entry('line',scroll)
    end
    if os.getenv('RS_TOWN_RED') and id==0x6a4 and cmd==0x4f and bus(pc+1)==0x16 then
        -- Seed just the butterfly draw. The game still makes the selection.
        put(0x0a,0) put(0x0b,0)
        entry('seed','0000')
    end
    if os.getenv('RS_TOWN_SEAHAWK') and cmd==0x34 and bus(pc+1)==0xcf then
        entry('town',string.format('%04X',word(0xd0a7)))
    end
    if beats and cmd==0x2b and bus(pc+1)>=16 then
        beats=beats+1
        entry('beat',bus(pc+1))
        shots[n+12]='beat'..beats
        if epilogue then entry('panel',string.format('%04X %04X',word(0xd0a7),word(0x78))) end
    end
    if os.getenv('RS_TOWN_GATE') and cmd==0x41 and bus(pc+1)==0 and bus(pc+3)==1 then
        entry('taunt',bus(pc+2))
        shots[n+8]='taunt'
    end
    if os.getenv('RS_TOWN_THEFT') and cmd==0x41 and bus(pc+1)==1 and bus(pc+2)==0x89 then
        shots[n+2]='realization'
    end
    if village and cmd==0x4f and bus(pc+1)==0x16 then
        assert(id==1)
        put(0x0a,0) put(0x0b,village)
        entry('draw',bus(pc+2)..' '..village)
    end
    if finale then
        if cmd==0x2b and bus(pc+1)==0xff then
            cards=cards+1
            entry('hold',cards)
            shots[n+18]='card'..cards
        end
        entry('stats',string.format('%06X %04X %04X %04X %04X %04X',pc,word(0xef00),word(0xef10),
              word(0xef20),word(0xef22),word(0xf00a)))
    end
    if hoard and (cmd==0x47 or cmd==0x42) then
        entry('award',string.format('%02X %02X %06X',cmd,read(0xef00),word(0xef01)+65536*read(0xef03)))
    end
    if frost=='fight' and id==0x6e6 and cmd==0x19 then
        assert(bus(pc+1)==0x1a)
        entry('battle',string.format('%06X',pc))
        entry('state',state())
        shots[n+180]='entrance'
        shots[n+420]='command'
        stop=n+430
        return
    end
    if (finale~="both" or cards==2) and boundary==cmd and (not following or bus(pc+1)==following)
        and (not tower or id~=0x6a or bus(pc+2)==3) then
        entry('handoff',string.format('%06X',pc))
        entry('state',state())
        -- The pub keeper's last two tiles are still uploading at +5.
        shots[n+((id==0x82 and cmd==0x43) and 20 or 5)]='end'
        stop=n+32
        return
    end
    if pick and (cmd==0x27 or cmd==0x31) then
        menus=menus+1
        pick=picks[menus] or pick
        entry('menu',read(0xd3c1))
        for i=1,pick do tap(n+i*22,'down') end
        shots[n+22*pick+16]=menus==1 and 'menu' or 'menu'..menus
        tap(n+22*pick+30,'a')
        last=n+22*pick+30
    elseif pick and cmd==0x2f then
        entry('choice',read(0xd3bf)..' '..read(0xd3c1))
    elseif cmd==0x2c then
        page=page+1
        shots[n+20]='page'..page
        tap(n+36,'a')
    end
end)
-- A final glyph reaches 3756 via 1BC2. Flag commands take 1C88.
hook(0xc03756,function()
    if stop then return end
    if pick and warp and read(0x77)>0 then
        entry('return',read(0x77))
        return
    end
    if warp and not stop then
        entry('exit',string.format('%02X%04X',read(0x7a),word(0x78)))
        entry('state',state())
        shots[n+20]='end'
        stop=n+60
    end
end)
emu.addEventCallback(function()
    local button
    if not warp then
        if n>=120 and n<300 and n%30<4 then button='start'
        elseif n>=330 and n<334 then button='a'
        elseif n>=540 and n<820 and n%30<4 then button=n>=600 and n<690 and 'start' or 'a' end
    elseif press[n] then button=press[n] end
    if button then emu.setInput({[button]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if not epilogue and last and not stop and n-last==60 then
        entry('wait',string.format('%04X',word(0x78)))
        shots[n]='wait'
        if os.getenv('RS_NINA_HOLD') and beats==5 and bus((read(0x7a)<<16)+word(0x78))==0x29 then
            assert(id==0x19 and kyrdlund=='nina')
            entry('held',120)
            shots[n+114]='reading'
            tap(n+128,'a')
        else
            tap(n+8,'a')
        end
    end
    if shots[n] then
        local out=assert(io.open(root..shots[n]..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n==stop and os.getenv('RS_TOWN_PAY') then
        entry('funds',string.format('%d %d',word(0xef01)+65536*read(0xef03),word(0xf31a)))
    end
    if n==stop and item then entry('item',word(0xf32a)) end
    if n==stop and (wallet or east or roster) then account() end
    if n==stop and (roster or roll) then members() end
    if n==stop then entry('done',page) emu.stop(0) end
    if n>=tonumber(os.getenv('RS_TOWN_LIMIT') or '2000') then fail('Unfinished resident') end
end,emu.eventType.endFrame)
end
