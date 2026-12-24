local root=assert(os.getenv("RS_OUT")).."/"
local case=assert(os.getenv("RS_CASE"))
local dest=tonumber(case:sub(1,3),16)
local row=tonumber(case:sub(5,5))
local frame=0
local log=assert(io.open(root.."tail.tsv","w"))
local function write(offset,v) emu.write(offset,v,emu.memType.snesWorkRam) end
local function read(offset) return emu.read(offset,emu.memType.snesWorkRam) end
local function word(offset) return read(offset)+read(offset+1)*256 end
local function hook(pc,f) emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory) end
local function event(tag)
    local pc=read(0x7a)*65536+word(0x78)
    log:write(string.format("%d %s %03X %06X %02X%02X %02X %02X %02X %02X %02X\n",frame,tag,word(0xd51b),pc,
        emu.read(pc,emu.memType.snesMemory),emu.read(pc+1,emu.memType.snesMemory),read(0xd3bf),read(0xd3c1),read(0xf4c2),read(0xf4ca),read(0xf4cb)))
    log:flush()
end
local function flag(index,x)
    local pos=0xf46a+index//2
    local old=read(pos)
    write(pos,index%2==0 and x*16+old%16 or old-old%16+x)
end
local function stop(k)
    event(k)
    emu.stop(0)
end
local pressed={}
local function press(t,key)
    for i=t,t+2 do pressed[i]=key end
end
-- Restore the real event dispatcher, then select the script and its flags.
-- D3BF (selection) and D3C1 (row count) are only observed.
hook(0x00FF00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    assert(word(0x8D)==0x406)
    write(0x8D,dest%256) write(0x8E,dest//256)
    if dest==0x4F6 then
        flag(0xCE,0) flag(0x97,0) flag(0x42,0)
        write(0xf31a,0xd0) write(0xf31b,0x07)
    elseif dest==0x684 then
        flag(0x80,0)
    else
        for n=0xe4,0xee do flag(n,0) end
        local k=tonumber(case:sub(7))
        flag(0xc1,k) flag(0xc2,k)
        write(0xf4cc,255) write(0xf4cd,255)
    end
    event("start")
end)
hook(0xC026CF,function() press(frame+25,"a") end)
hook(0xC01BC6,function()
    local pc=read(0x7a)*65536+word(0x78)
    local code=emu.read(pc,emu.memType.snesMemory)
    if code<0x50 then event("step") end
    if code==0x27 or code==0x31 then
        event("menu")
        -- The loop cases stop at confirmation. Never choose a synthetic row.
        if dest==0xA75 or dest==0xA8D or read(0xd3c1)>9 then stop("excess") return end
        for i=1,row do press(frame+20*i,"down") end
        press(frame+20*row+28,"a")
    end
    if pc==0xFB54BF or pc==0xFB54D5 or pc==0xFBD187 then event("inspect") end
end)
-- Read the actual cursor after 2F, and the queue tail after 30.
hook(0xC02E90,function()
    event("select")
    if word(0x78)==0xD1FA or word(0x78)==0xD1FC then stop("second") end
end)
hook(0xC02EEC,function()
    local slot=0xd6bd+word(0xd6bb)-2
    stop(string.format("queue-%02X%02X",read(slot),read(slot+1)))
end)
hook(0xC03756,function()
    event("ret")
    if read(0x77)==0 then stop("end") end
end)
emu.addEventCallback(function()
    local key=pressed[frame]
    emu.setInput(key and {[key]=true} or {a=false},0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    if frame==2100 then stop("limit") end
end,emu.eventType.endFrame)
