-- Test-only setup for six schools. Keep the native reader, spell list,
-- help selector and controls. No changes to the playable image or saves.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."spells.tsv","w"))
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function w(x) return r(x)+256*r(x+1) end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function dump(name,addr,n)
    local data={}
    for j=addr,addr+n-1 do data[#data+1]=string.char(r(j)) end
    save(name..".bin",table.concat(data))
end
local function record(fmt,...)
    log:write(frame," ",string.format(fmt,...),"\n")
    log:flush()
end
local index=0
local function watch(pc)
    if frame<13400 then return end
    if pc==0xC542A1 then
        record("help %02X",emu.getState()["cpu.x"])
    elseif pc==0xC5D7A3 or pc==0xC5DDA0 then
        index=index+1
        record("%06X %02X%04X %02d %04X",pc,r(0x677),w(0x675),r(0x606),w(0x60A))
        dump(index.."-before",0x2B28,1920)
    else
        record("%06X %d",pc,index)
        dump(index.."-after",0x2B28,1920)
    end
end
for _,pc in ipairs({0xC542A1,0xC5D7A3,0xC5DDA0,0xC5D7A6,0xC5DDA3}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="down",[13500]="a",
            [13560]="down",[13590]="down",[13620]="down"}
local shots={}
local seeds={}
for school=0,5 do
    local first=13680+school*360
    seeds[first-20]=170+school*7
    keys[first]="a"
    keys[first+300]="b"
    shots[first+40]=tostring(170+school*7)
    for j=1,7 do
        keys[first+30+30*j]="down"
        shots[first+50+30*j]=j==7 and "wrap"..school or tostring(170+school*7+j)
    end
end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    local first=seeds[frame]
    if first then
        if first==170 then
            assert(r(0xF1AD)==2)
            for j=0,7 do assert(r(0xF1BF+j)==255) end
            for j=0,5 do emu.write(0xF1AA+j,0,emu.memType.snesWorkRam) end
        end
        for j=0,6 do emu.write(0xF1BF+j,first+j,emu.memType.snesWorkRam) end
        record("school %d",first)
    end
    local shot=shots[frame]
    if shot then
        record("screen %s %d %d %d",shot,r(0x3D84),r(0xF19C),r(0xF19D))
        save(shot..".png",emu.takeScreenshot())
        dump(shot,0xF180,128)
    end
end,emu.eventType.endFrame)
