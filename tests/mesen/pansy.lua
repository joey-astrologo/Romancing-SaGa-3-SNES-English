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
local start={0xc237cb,0xc244c1,0xc2c9d2}
local call={0xc237cb,0xc244db,0xc2c9e2}
local stop={0xc237cf,0xc244df,0xc2c9e6}
local function trace(pc)
    if done then return end
    local row=cases[index]
    local kind,ptr,bank,actor,origin,width,event,len=table.unpack(row)
    if pc==start[kind] and not active then
        active=true
        if ptr~=0 then
            put(0x9aa,ptr)
            byte(0x9ac,bank)
            put(0x99e,actor)
            put(0xd51b,event)
            byte(0x94b,len)
            if kind==3 then put(0x97a,origin)put(0x97c,0x200+2*(width-1))end
            if kind~=2 then put(0x980,width)end
        end
    end
    if active and pc==call[kind] then
        if ptr~=0 then
            put(0x97e,origin)
            put(0x980,width)
        end
        save(pc)
    elseif active and pc==stop[kind] then
        save(pc)
        active=false
        done=true
        if index==#cases then log:close()emu.stop(0)end
    end
end
for _,pc in ipairs({0xc237cb,0xc237cf,0xc244c1,0xc244db,0xc244df,0xc2c9d2,0xc2c9e2,0xc2c9e6}) do hook(pc,trace)end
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
    local lower=cases[index][1]==3
    local a=frame%30<4
    local l=false
    if lower and frame>=10560 then
        l=frame<10564
        a=frame>=10620 and frame<10624 or frame>=10680 and a
    end
    emu.setInput({a=a,l=l},0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    if frame>11100 then emu.stop(1)end
end,emu.eventType.endFrame)
