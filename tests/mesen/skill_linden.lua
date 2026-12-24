-- F06. Open Skills once on the ordinary controller route before touching
-- the list. Only change equipped IDs in test RAM. Leave all costs alone.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."costs.tsv","w"))
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function w(x) return r(x)+256*r(x+1) end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function bytes(mem,addr,n)
    local data={}
    for j=addr,addr+n-1 do data[#data+1]=string.char(emu.read(j,mem)) end
    return table.concat(data)
end
local function record(fmt,...)
    log:write(frame," ",string.format(fmt,...),"\n")
    log:flush()
end
local last=0
local function writer(addr,value)
    if frame<13610 then return end
    local cpu=emu.getState()
    last=cpu["cpu.k"]*65536+cpu["cpu.pc"]
end
emu.addMemoryCallback(writer,emu.callbackType.write,0x608,0x608,emu.cpuType.snes,emu.memType.snesWorkRam)
local function watch(pc)
    if frame<13610 then return end
    local s=emu.getState()
    local queue=""
    if pc==0xc548d1 then
        local offset=0x3fde+w(0x610)-11
        for i=offset,offset+10 do queue=queue..string.format("%02X",r(i)) end
    end
    record("%06X %d %d %d %d %04X %04X %06X %s",pc,r(0x664),r(0x642),r(0x608),r(0x641),
        s["cpu.x"],s["cpu.y"],last,queue)
end
for _,pc in ipairs({0xc54839,0xc546ee,0xc546f1,0xc54719,0xc5483c,0xc548ce,0xc548d1}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",
            [13530]="down",[13560]="down",[13590]="down"}
local pages={
    {"natural"},
    {"forced",148,149,150,151,152,153,154,155},
    {"swapped",149,148,150,151,152,153,154,155},
    {"double",29,26,15,17,110,19,20,29},
    {"single",19,20,29,26,15,148,149,39},
    {"power",39,73,74,75,76,77,78,79},
    {"restored"}
}
local shots,seeds={},{}
for j,page in ipairs(pages) do
    local first=13620+(j-1)*480
    seeds[first-10]=page
    keys[first]="a"
    keys[first+90]="left"
    keys[first+360]="b"
    keys[first+420]="b"
    shots[first+116]=page[1]
end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false,select=false,down=false,left=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
local initial
emu.addEventCallback(function()
    frame=frame+1
    local page=seeds[frame]
    if page then
        if page[1]=="natural" then
            initial=bytes(emu.memType.snesWorkRam,0xf200,128)
            save("initial.bin",initial)
        elseif page[1]=="restored" then
            for j=1,8 do emu.write(0xf236+j,initial:byte(0x37+j),emu.memType.snesWorkRam) end
        else
            for j=1,8 do emu.write(0xf236+j,page[j+1],emu.memType.snesWorkRam) end
        end
        record("page %s",page[1])
    end
    local shot=shots[frame]
    if shot then
        record("screen %s %d",shot,r(0x3d84))
        save(shot..".png",emu.takeScreenshot())
        save(shot..".bin",bytes(emu.memType.snesWorkRam,0xf200,128))
        local vram={}
        for j=0,15 do vram[j+1]=bytes(emu.memType.snesVideoRam,0x99da+64*j,4) end
        save(shot..".tiles",table.concat(vram))
    end
end,emu.eventType.endFrame)
