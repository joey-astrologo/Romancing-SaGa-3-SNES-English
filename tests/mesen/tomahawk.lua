-- Keep the existing opening and Tomahawk controls. Open the technique menu
-- immediately after the first battle, before the next wandering encounter.
dofile(assert(os.getenv("RS_OPENING")))
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."tomahawk.tsv","w"))
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function w(x) return r(x)+256*r(x+1) end
local function dump(name,base,length)
    local f=assert(io.open(root..name..".bin","wb"))
    local bytes={}
    for i=base,base+length-1 do bytes[#bytes+1]=string.char(r(i)) end
    f:write(table.concat(bytes))
    f:close()
end
local row
local function watch(pc)
    if pc==0xC2CC1A or pc==0xC2CC1E then
        if r(0x9AC)~=0xFD or w(0x9AA)~=0x29F0 then return end
        log:write(string.format("%d %06X %04X %d\n",frame,pc,w(0x97E),r(0x980)))
        dump(pc==0xC2CC1A and "bubble-before" or "bubble-after",0xA000,2048)
    elseif frame>=13500 then
        if pc==0xC5D7A3 or pc==0xC5DDA0 then
            row=nil
            if r(0x677)~=0xFD then return end
            local source=w(0x675)
            row=({[0x29F0]="name",[0x64E8]="first",[0x64F5]="second"})[source]
            if row then
                log:write(string.format("%d %06X %04X %d %04X\n",frame,pc,source,r(0x606),w(0x60A)))
                dump(row.."-before",0x2B28,1152)
            end
        elseif row then
            log:write(string.format("%d %06X %s\n",frame,pc,row))
            dump(row.."-after",0x2B28,1152)
            row=nil
        end
    end
    log:flush()
end
for _,pc in ipairs({0xC2CC1A,0xC2CC1E,0xC5D7A3,0xC5D7A6,0xC5DDA0,0xC5DDA3}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",[13530]="a",[13650]="left"}
emu.addEventCallback(function()
    if frame<13140 then return end
    local key=keys[frame-frame%30]
    local pad={a=false}
    if key and frame%30<4 then pad[key]=true end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local screens={[10680]="hand_axe",[10700]="tomahawk",[10730]="wolf",[10750]="fairy",
               [11485]="call",[11570]="throw",[11650]="damage",[12360]="remaining",
               [13620]="list",[13740]="technique"}
emu.addEventCallback(function()
    frame=frame+1
    local name=screens[frame]
    if name then
        local f=assert(io.open(root..name..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
    end
end,emu.eventType.endFrame)
