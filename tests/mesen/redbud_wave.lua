-- Assisted single draws. Reset to one known battle checkpoint after every call.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local function read(p)return emu.read(p,ram)end
local function byte(p,v)emu.write(p,v%256,ram)end
local function put(p,v)byte(p,v)byte(p+1,v//256)end
local function w(p)return read(p)+read(p+1)*256 end
local function hook(pc,callback)
    emu.addMemoryCallback(callback,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function file(path)
    local f=assert(io.open(root..path,"rb"))
    local data=f:read("*all")
    f:close()
    return data
end
local state=file("../start.mss")
local args=file("../cases.tsv")
local cases={}
for line in args:gmatch("[^\n]+") do
    local row={}
    for num in line:gmatch("%x+") do row[#row+1]=tonumber(num,16) end
    assert(#row==8)
    cases[#cases+1]=row
end
local index,frame,active,done=1,10400,false,false
local log=assert(io.open(root.."draw.tsv","w"))
local function save(pc)
    local s=emu.getState()
    log:write(string.format("%d %06X %d %04X %02X %04X %04X %04X %02X %04X %04X %04X %04X %02X %d %d %04X %04X %02X\n",
        index,pc,frame,w(0x9aa),read(0x9ac),w(0x97e),w(0x980),w(0x99e),read(0x94b),
        s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s["cpu.ps"],s.masterClock,s["ppu.scanline"],
        w(0x964),w(0xd51b),s["cpu.dbr"]or 0))
    log:flush()
    local out=assert(io.open(root..string.format("%d-%06X.bin",index,pc),"wb"))
    local t={}
    for i=0x8200,0xb9ff do t[#t+1]=string.char(read(i))end
    out:write(table.concat(t))
    out:close()
end
hook(0xc2cc41,function()
    if done or active then return end
    active=true
    put(0x9aa,cases[index][2])
end)
hook(0xc2cc78,function()
    if done or not active then return end
    local _,ptr,bank,actor,origin,width,event,len=table.unpack(cases[index])
    put(0x99e,actor)
    put(0xd51b,event)
    put(0x97e,origin)
    if width~=0 then put(0x980,width)end
    byte(0x94b,len)
    save(0xc2cc78)
end)
hook(0xc2cc7c,function()
    if active and not done then
        save(0xc2cc7c)
        done=true
        active=false
        if index==#cases then log:close()emu.stop(0)end
    end
end)
hook(0xff00,function()emu.loadSavestate(state)end)
hook(0xff07,function()
    if done and index<#cases then
        index=index+1
        done=false
        frame=10400
        emu.loadSavestate(state)
    end
end)
emu.addEventCallback(function()
    emu.setInput({a=frame%30<4},0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    if frame>11700 then emu.stop(1)end
end,emu.eventType.endFrame)
