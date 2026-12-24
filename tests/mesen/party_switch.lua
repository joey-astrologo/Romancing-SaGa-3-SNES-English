-- Controller-only Julian route. Track each title upload, six Down
-- presses (including wraparound), and every frame of each switch.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local count=0
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function read(x) return emu.read(x,emu.memType.snesWorkRam) end
local function word(x) return read(x)+256*read(x+1) end
local log=assert(io.open(root.."panel.tsv","w"))
local function hook(pc,fn)
    emu.addMemoryCallback(function()
        if frame>13400 then fn() log:flush() end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xC5D24B,function()
    count=count+1
    log:write(frame," title ",(word(0x675)-0x1C80)//10,"\n")
end)
hook(0xC5D2B5,function() log:write(frame," sex ",(word(0x675)-0xFA08)//4,"\n") end)
hook(0xC52E6C,function()
    local data={}
    for i=0,3071 do data[i+1]=string.char(read(0x2b28+i)) end
    save("english"..count..".bin",table.concat(data))
    log:write(frame," overlay ",count,"\n")
end)
-- The field-only switch copy uses the original title and sex sources.
-- Record its staged header before DMA and the party after each redraw.
hook(0xE3F4A2,function()
    count=count+1
    log:write(frame," direct ",(word(0x675)-0x1C80)//10,"\n")
end)
hook(0xE3F50C,function() log:write(frame," sex ",(word(0x675)-0xFA08)//4,"\n") end)
hook(0xE3F50F,function()
    local data={}
    for i=0,639 do data[i+1]=string.char(read(0x2b28+i)) end
    save("header"..count..".bin",table.concat(data))
end)
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="a",[14070]="b"}
for i=1,6 do keys[13440+90*i]="down" end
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
    local t=frame-13440
    if t>=0 and t<630 and (t%90<=16 or t%90==60) or frame==14140 then
        save(frame..".png",emu.takeScreenshot())
        if t%90==60 or frame==14140 then
            local data={}
            for i=0,1023 do data[i+1]=string.char(read(0xF000+i)) end
            save(frame..".bin",table.concat(data))
        end
    end
end,emu.eventType.endFrame)
