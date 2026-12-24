-- Exercise the first 170 page exactly as spell_list.lua does. The next
-- pages separate the school granted row from an artificial equipped ID.
local root=assert(os.getenv("RS_OUT")).."/"
local log=assert(io.open(root.."cost.tsv","w"))
local frame=0
local ram=emu.memType.snesWorkRam
local function read(p) return emu.read(p,ram) end
local function save(name,data)
    local file=assert(io.open(root..name,"wb"))
    file:write(data)
    file:close()
end
local function data(start,n)
    local t={}
    for i=0,n-1 do t[#t+1]=string.char(read(start+i)) end
    return table.concat(t)
end
local function record(fmt,...)
    log:write(frame," ",string.format(fmt,...),"\n")
    log:flush()
end
local last={}
emu.addMemoryCallback(function(addr,value)
    if frame<13500 then return end
    local s=emu.getState()
    last[addr]=s["cpu.k"]*65536+s["cpu.pc"]
end,emu.callbackType.write,0x606,0x608,emu.cpuType.snes,ram)
local function watch(pc)
    if frame<13660 then return end
    local s=emu.getState()
    record("%06X %02X %02X %02X %04X %04X %02X %02X %02X %06X %06X %06X",
        pc,read(0x664),read(0x642),s["cpu.a"]%256,s["cpu.x"],s["cpu.y"],
        read(0x606),read(0x607),read(0x608),last[0x606] or 0,last[0x607] or 0,last[0x608] or 0)
end
for _,pc in ipairs({0xc54839,0xc546ee,0xc546f1,0xc54719,0xc5483c,0xc5485e,0xc548ce,0xc548d1,0xc542a1}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="down",[13500]="a",
            [13560]="down",[13590]="down",[13620]="down"}
local pages={"170","school","squall","shift","restore"}
local seeds,shots={},{}
for i,key in ipairs(pages) do
    local first=13680+360*(i-1)
    seeds[first-20]=key
    keys[first]="a"
    keys[first+300]="b"
    shots[first+40]=key
end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
local initial
emu.addEventCallback(function()
    frame=frame+1
    local key=seeds[frame]
    if key then
        if not initial then
            initial=data(0xf180,128)
            save("initial.bin",initial)
            assert(read(0xf1ad)==2 and data(0xf1bf,8)==string.rep("\xff",8))
        end
        for j=0,5 do
            local level=0
            if key=="school" and j==0 then level=2 end
            if key=="squall" or key=="restore" then level=initial:byte(43+j) end
            if read(0xf1aa+j)~=level then emu.write(0xf1aa+j,level,ram) end
        end
        for j=0,7 do
            local id=255
            if key=="170" and j<7 then id=170+j end
            if key=="shift" and j<2 then id=171-j end
            if read(0xf1bf+j)~=id then emu.write(0xf1bf+j,id,ram) end
        end
        record("page %s",key)
    end
    local shot=shots[frame]
    if shot then
        record("screen %s %d",shot,read(0x3d84))
        save(shot..".png",emu.takeScreenshot())
        save(shot..".bin",data(0xf180,128))
    end
end,emu.eventType.endFrame)
