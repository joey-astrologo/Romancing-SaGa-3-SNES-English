-- Navigate from a cold boot to Khalid's technique list, cancel the first
-- Forget selection, then forget Artful Slash in the isolated replay.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."categories.tsv","w"))
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function record(addr)
    log:write(string.format("%d %06X %02X %02X%02X%02X%02X\n",frame,addr,r(0x600),
        r(0xF237),r(0xF238),r(0xF239),r(0xF23A)))
    log:flush()
end
for _,pc in ipairs({0xC53440,0xC54414,0xC54425,0xC542A1}) do
    emu.addMemoryCallback(record,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",[13530]="down",
            [13560]="down",[13590]="down",[13620]="a",[14040]="a",[14130]="b",
            [14220]="a",[14310]="down",[14400]="a",[14490]="b"}
for i=0,8 do keys[13740+30*i]="down" end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
local shots={[13430]=true,[13610]=true,[13706]=true,[14096]=true,[14186]=true,[14396]=true,
             [14456]=true,[14546]=true}
for i=0,8 do shots[13766+30*i]=true end
emu.addEventCallback(function()
    frame=frame+1
    if shots[frame] then
        record(0)
        local f=assert(io.open(root..frame..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
        local data={}
        for i=0x6800,0xBFFF do data[#data+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
        f=assert(io.open(root..frame..".bin","wb"))
        f:write(table.concat(data))
        f:close()
    end
end,emu.eventType.endFrame)
