-- Play Khalid from power on. Log only event 847 and its handoff to 84A.
return function(root,hook,entry,read,word,fail,tick)
local start=tonumber(os.getenv('RS_NOOR_START'),16)
local finish=tonumber(os.getenv('RS_NOOR_END'),16)
local slow=os.getenv('RS_NOOR_HOLD')
local n,page,beat=0,0,0
local started,stop=false,nil
local keys,shots={},{}
local pad={[0]='b',[3]='start',[4]='up',[5]='down',[6]='left',[7]='right',[8]='a'}
for frame,k in os.getenv('RS_NOOR_KEYS'):gmatch('(%d+)=(%d+)') do
    keys[tonumber(frame)]=assert(pad[tonumber(k)])
end
local function dump(a,b)
    local out={}
    for j=a,b-1 do out[#out+1]=string.format('%02X',read(j)) end
    return table.concat(out)
end
local function snapshot(label)
    entry(label,dump(0xf000,0xf30a)..dump(0xf30e,0xf56a))
    entry('map',string.format('%03X %04X %04X',word(0xd0a7),word(0xd9aa),word(0xd9ac)))
end
local function bus(a) return emu.read(a,emu.memType.snesMemory,false) end
hook(0xc01b4c,function()
    if started and not stop then
        entry('request',string.format('%03X',word(0x8d)))
    end
end)
hook(0xc01bc6,function()
    if stop then return end
    local pc=read(0x7a)*65536+word(0x78)
    if pc==start and not started then
        started=true
        entry('name',dump(0xf300,0xf308))
        snapshot('start')
    end
    if not started then return end
    if word(0xd51b)==0x84a then
        snapshot('state')
        entry('next',string.format('%06X',pc))
        stop=n+60
        shots[n+50]='next'
        return
    end
    if pc<start or pc>=finish then return end
    local cmd=bus(pc)
    entry('op',string.format('%06X %02X',pc,cmd))
    if cmd==0x2c then
        page=page+1
        shots[n+18]='page'..page
        local press=n+36
        if slow and page>=24 then
            press=press+100
            shots[press-4]='hold'..page
        end
        for j=press,press+3 do keys[j]='a' end
        entry('tap',press)
    elseif cmd==0x2b and bus(pc+1)>=16 then
        beat=beat+1
        entry('beat',bus(pc+1))
        shots[n+15]='beat'..beat
    end
end)
emu.addEventCallback(function()
    local button=keys[n]
    if not started and not button and n>=1690 and n%30<4 then button='a' end
    if started and n<tonumber(os.getenv('RS_NOOR_READY')) then button=nil end
    if button then emu.setInput({[button]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if shots[n] then
        local out=assert(io.open(root..shots[n]..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n==stop then entry('done',page) emu.stop(0) end
    if n==5800 then
        entry('stuck',string.format('%03X %02X%04X',word(0xd51b),read(0x7a),word(0x78)))
        local out=assert(io.open(root..'stuck.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
        fail('Khalid incomplete')
    end
end,emu.eventType.endFrame)
end
