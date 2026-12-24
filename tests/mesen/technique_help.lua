-- Cold boot with normal Tomahawk controls, then select Khalid. Reuse local
-- checkpoints for the three battle branches and one isolated menu fixture.
local root=assert(os.getenv("RS_OUT")).."/"
local case=assert(os.getenv("RS_CASE"))
local count=({parry=1,slash=2,moon=3})[case]
local frame=case=="menu" and 0 or count and 10400 or 13600
local log=assert(io.open(root.."rows.tsv","w"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function w(x) return r(x)+256*r(x+1) end
local function record(fmt,...)
    log:write(frame," ",string.format(fmt,...),"\n")
    log:flush()
end
local function dump(key,base,size)
    local f=assert(io.open(root..key..".bin","wb"))
    local buf={}
    for j=base,base+size-1 do buf[#buf+1]=string.char(r(j)) end
    f:write(table.concat(buf))
    f:close()
end
if case=="menu" then
    dofile(assert(os.getenv("RS_OPENING")))
    local saved={}
    hook(0x00FF07,function()
        if (frame==10400 or frame==13600) and not saved[frame] then
            saved[frame]=true
            local f=assert(io.open(root..frame..".mss","wb"))
            f:write(emu.createSavestate())
            f:close()
        end
    end)
else
    hook(0x00FF00,function()
        local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
        emu.loadSavestate(f:read("*all"))
        f:close()
    end)
end
local index=0
local function watch(pc)
    if count then
        if pc==0xC2CC1A or pc==0xC2CC1E then
            record("%06X %02X%04X %04X %d",pc,r(0x9AC),w(0x9AA),w(0x97E),r(0x980))
            dump(pc==0xC2CC1A and "before" or "after",0x9C00,1024)
        end
    elseif frame>=13610 then
        if pc==0xC542A1 then
            record("skill %02X",emu.getState()["cpu.x"])
        elseif pc==0xC5D7A3 or pc==0xC5DDA0 then
            index=index+1
            record("%06X %02X%04X %02d %04X",pc,r(0x677),w(0x675),r(0x606),w(0x60A))
            dump(index.."-before",0x2B28,1920)
        elseif pc==0xC5D7A6 or pc==0xC5DDA3 then
            record("%06X %d",pc,index)
            dump(index.."-after",0x2B28,1920)
        end
    end
end
for _,pc in ipairs({0xC2CC1A,0xC2CC1E,0xC542A1,0xC5D7A3,0xC5D7A6,0xC5DDA0,0xC5DDA3}) do hook(pc,watch) end
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",[13530]="down",
            [13560]="down",[13590]="down",[13620]="a",[13740]="left",[13830]="down",
            [13920]="down",[14010]="down"}
emu.addEventCallback(function()
    if count then
        if frame<10499 or frame>=10560 then
            if frame%30<4 then emu.setInput({a=true},0) end
        elseif frame>=10500 and frame<10500+20*count and frame%20<4 then
            emu.setInput({down=true},0)
        end
    elseif frame>=13140 then
        local pad={a=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
local screens={[13710]="list",[13800]="parry",[13890]="slash",[13980]="third",[14060]="wrap"}
if count then
    screens={[10550]="selected",[11650]="outcome"}
    if case=="slash" then screens[11385]="speech" end
    if case=="moon" then screens[11401]="speech" end
end
emu.addEventCallback(function()
    frame=frame+1
    if case=="seed" and frame==13610 then
        -- Demilune is normally supplied by Khamsin. Only the fixture puts
        -- its ID into the third equipped technique slot in place of Sweep.
        assert(r(0xF239)==0x6E)
        record("slot F239 6E 1E")
        emu.write(0xF239,0x1E,emu.memType.snesWorkRam)
    end
    if count and frame>=10550 and frame%10==0 then
        record("status %02X %02X %02X %d %d %d",r(0x2280),r(0x1545),r(0x1542),
               r(0x229A),w(0x2014),w(0x2094))
    end
    local key=screens[frame]
    if key then
        local f=assert(io.open(root..key..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
    end
    if count and frame>=12000 or case=="seed" and frame>=14075 then
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
