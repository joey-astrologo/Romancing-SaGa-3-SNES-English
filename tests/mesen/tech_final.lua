-- Only the equipped list in Khalid's replay copy is seeded. Traverse
-- eight slots, wrap once, then leave Skills before the next fixture.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."skills.tsv","w"))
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
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",
            [13530]="down",[13560]="down",[13590]="down"}
local pages={{148, 149, 150, 151, 152, 153, 154, 155}, {156, 157, 159, 158, 160, 161, 162, 163}, {164, 165, 167, 168, 220, 221, 222, 223}, {224, 225, 226, 227, 228, 229, 230, 231}, {232, 233, 234, 235, 236, 237, 238, 239}, {240, 241, 242, 243, 244, 245, 246, 247}, {248, 15, 16, 17, 30, 56, 110, 111}}
local shots={}
local seeds={}
for j,page in ipairs(pages) do
    local first=13620+(j-1)*480
    seeds[first-10]=page
    keys[first]="a"
    keys[first+90]="left"
    keys[first+360]="b"
    keys[first+420]="b"
    shots[first+116]=tostring(page[1])
    for i=1,8 do
        keys[first+90+i*30]="down"
        shots[first+116+i*30]=i==8 and "wrap"..j or tostring(page[i+1])
    end
end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false,select=false,down=false,left=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    local page=seeds[frame]
    if page then
        if page[1]==148 then
            assert(r(0xF237)==15 and r(0xF238)==17 and r(0xF239)==110)
        end
        for i,k in ipairs(page) do emu.write(0xF236+i,k,emu.memType.snesWorkRam) end
        record("page %d",page[1])
    end
    local shot=shots[frame]
    if shot then
        record("screen %s %d %d %d",shot,r(0x3D84),r(0xF21A),r(0xF21B))
        save(shot..".png",emu.takeScreenshot())
        dump(shot,0xF200,128)
    end
end,emu.eventType.endFrame)
