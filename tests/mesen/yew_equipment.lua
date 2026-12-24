-- A second entry point runs the controller-only six-member switch route.
if os.getenv('RS_OPENING') then
    local root=assert(os.getenv('RS_OUT'))..'/'
    local frame=0
    local function read(pos) return emu.read(pos,emu.memType.snesWorkRam) end
    local function word(pos) return read(pos)+256*read(pos+1) end
    local function dump(name,pos,n,space)
        local data={}
        for i=0,n-1 do data[i+1]=string.char(emu.read(pos+i,space)) end
        local f=assert(io.open(root..frame..name,"wb"))
        f:write(table.concat(data)) f:close()
    end
    local states=assert(io.open(root.."states.tsv","w"))
    local beam=assert(io.open(root.."beam.tsv","w"))
    emu.addMemoryCallback(function(_,v)
        if frame>=13438 and frame<14145 then
            local s=emu.getState()
            beam:write(string.format("%d %d %d %d\n",frame,s["ppu.scanline"],s["memoryManager.hClock"],v))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    dofile((os.getenv('RS_OPENING'):gsub('opening.lua$','party_switch.lua')))
    emu.addEventCallback(function()
        frame=frame+1
        if frame>=13430 and frame<14145 then
            states:write(string.format("%d %04X %04X %04X %04X %04X %02X %02X %02X %02X\n",
                frame,word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),read(0x6d6),read(0x6d7),read(0x3d41),read(0x3d7f)))
        end
        local dt=frame-13440
        if dt>=0 and dt<630 and (dt%90<=16 or dt%90==60) or frame==14140 then
            dump(".vram",0,65536,emu.memType.snesVideoRam)
            dump(".party",0xf000,1280,emu.memType.snesWorkRam)
        end
        if frame==14145 then states:close() beam:close() end
    end,emu.eventType.endFrame)
    return
end

-- Katarina's field selector. Only the wide fixture seeds extra actors
-- and the final seven display counters, never the gear or inventory.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local bag=root:find("/bag/",1,true)
    local wide=root:find("/wide/",1,true)
    local keys={[7860]="select",[7980]="a",[8070]="a",[8190]="down",[8250]="down",
                [8310]="down",[8370]="down",[8490]="a",[8580]="up",[8670]="a",
                [8790]="b",[8910]="b",[9030]="down",[9120]="a",[9210]="b",[9300]="b"}
    if bag then
        keys={[7860]="select",[7980]="a",[8070]="b",[8160]="down",[8220]="down",[8280]="down",[8340]="a",
              [8460]="a",[8550]="a",[8730]="down",[8820]="a",[8910]="a",
              [9090]="down",[9180]="a",[9270]="a",[9360]="b",[9480]="a",[9570]="a",[9660]="a",
              [9960]="up",[10050]="a",[10140]="b",[10230]="b",[10320]="b",[10470]="down"}
    end
    if wide then
        keys={[7860]="select",[7980]="a",[8610]="b",[8730]="b"}
        for i=1,6 do keys[7980+90*i]="down" end
    end
    local function write(pos,v) emu.write(pos,v,emu.memType.snesWorkRam) end
    local function dump(name,pos,n,space)
        local data={}
        for i=0,n-1 do data[i+1]=string.char(emu.read(pos+i,space)) end
        local f=assert(io.open(root..frame..name,"wb"))
        f:write(table.concat(data)) f:close()
    end
    local function supply()
        assert(read(0xf000)==7 and read(0xf319)==1)
        for i,id in ipairs({0,1,2,4,6}) do
            local base=0xf000+128*i
            for j=0,127 do write(base+j,read(0xf000+j)) end
            write(base,id)
        end
        write(0xf319,6)
    end
    for _,pc in ipairs({0xC5D42A,0xE3F681,0x5DF681}) do
        hook(pc,function()
            if frame<7900 or not wide then return end
            local j=emu.getState()["cpu.y"]
            local i=read(0x6d7)
            local v=({0,8,9,10,11,20,22,28,33,40,50,65,77,88,99})[(7*i+j)%15+1]
            local color=(i+j)%3
            write(0x4f81+j,v) write(0x4f88+j,color)
            entry("assist",string.format("%d %d %d %d",i,j,v,color))
        end)
    end
    for _,pc in ipairs({0xC53C02,0xC53C09,0xC53C72,0xC53C79,0xC52E45,0xC52E70,0x5DF95A,0xC5D209,
                    0x5DF980,0xC53C41,0xC53CB4}) do
        hook(pc,function()
            if frame>=7900 and (pc~=0xC53C41 or frame%30==0) then
                entry("draw",string.format("%06X %02X %02X %02X %02X %04X %04X",pc,read(0x6d6),read(0x6d7),
                    read(0x3d41),read(0x3d7f),word(0x2b24),word(0x2b26)))
            end
        end)
    end
    local beam=assert(io.open(root.."beam.tsv","w"))
    emu.addMemoryCallback(function(_,v)
        if frame>=7978 then
            local s=emu.getState()
            beam:write(string.format("%d %d %d %d\n",frame,s["ppu.scanline"],s["memoryManager.hClock"],v))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==7800 and wide then supply() end
        if frame==7800 and bag then
            for j,id in ipairs({0,3,224,5}) do write(0xf328+2*j,id) write(0xf329+2*j,2) end
            write(0xf014,60)
            write(0xf01a,1)
        end
        if frame>=7800 then
            entry("state",string.format("%04X %04X %04X %04X %04X %02X %02X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),read(0x6d6),read(0x6d7),read(0x3d41),read(0x3d7f)))
        end
        local dt=frame-7980
        local changing=dt>=0 and dt%90<=16 and (dt<17 or wide and dt<630)
        if frame>=7950 and (frame%30==0 or changing) then
            local shot=assert(io.open(root..frame..".png","wb"))
            shot:write(emu.takeScreenshot()) shot:close()
            dump(".vram",0,65536,emu.memType.snesVideoRam)
            dump(".party",0xf000,1280,emu.memType.snesWorkRam)
        end
        if frame==(wide and 8820 or bag and 10620 or 9420) then beam:close() entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
