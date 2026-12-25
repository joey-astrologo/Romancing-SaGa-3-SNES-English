-- Cycle through actual formation choices with the original controller,
-- using a reduced roster or additional unlock flags on assisted routes.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    -- Mesen may deliver callbacks after stop has been requested.
    local finished=false
    local function save(name,bytes)
        local f=assert(io.open(root..name,'wb'))
        f:write(bytes) f:close()
    end
    local function bytes(addr,n,space)
        local t={}
        for i=0,n-1 do t[#t+1]=string.char(emu.read(addr+i,space or emu.memType.snesWorkRam)) end
        return table.concat(t)
    end
    local size=tonumber(root:match('/n([3-6])/'))
    local count=({[3]=3,[4]=4,[5]=4,[6]=11})[size] or 1
    local last=1800+count*450
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',
                [1080]='down',[1140]='down',[1200]='a',[1320]='down'}
    for i=0,count-1 do
        local f=1410+i*450
        keys[f]='down' keys[f+150]='a' keys[f+300]='b'
    end
    keys[last-390]='b' keys[last-240]='b'
    emu.addEventCallback(function()
        if finished then return end
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 then key='start' end
        if key and frame%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    for _,pc in ipairs({0xc2e66e,0xc2e672,0xc2e71b,0xc2e71f,0xc2e77c,0xc2e780}) do
        hook(pc,function()
            if finished then return end
            local s=emu.getState()
            local dp=s['cpu.d']
            entry('stage',string.format('%06X %04X %04X %04X %04X %04X %04X %02X %02X %d %d',
                pc,s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.sp'],word(dp+0xaa),word(dp+0x7e),read(dp+0x80),
                read(0xf322),s['ppu.scanline'],s['memoryManager.hClock']))
            save(string.format('%d-%06x-%04x.dp',frame,pc,word(dp+0x7e)),bytes(dp,256))
        end)
    end
    emu.addMemoryCallback(function(_,v)
        if not finished and frame>=780 then
            local s=emu.getState()
            entry('beam',string.format('%d %d %d',v,s['ppu.scanline'],s["memoryManager.hClock"]))
        end
    end,emu.callbackType.write,0x002100,0x002100,emu.cpuType.snes,emu.memType.snesMemory)
    local function set(i,v) emu.write(i,v,emu.memType.snesWorkRam) end
    emu.addEventCallback(function()
        if finished then return end
        frame=tick()
        if frame==710 and size then
            assert(read(0xf319)==6)
            if size<6 then
                set(0xf319,size)
                set(0xf322,({[3]=24,[4]=16,[5]=0})[size])
                for i=0,5 do set(0xf323+i,i<size and i or 255) end
            else
                set(0xf320,255)
                set(0xf321,224)
            end
            entry('fixture',string.format('%d %02X %04X',size,read(0xf322),word(0xf320)))
        end
        if frame>=680 then
            entry('state',string.format('%04X %04X %04X %04X %04X %02X %02X %02X %02X %02X',
                 word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),
                 read(0x3d41),read(0x3d7f),read(0xf319),read(0xf080),read(0xf322)))
        end
        if frame==900 or frame==1380 or frame>=1560 and ((frame-1680)%450==0 or
          (frame-1830)%450==0) or frame==last then
            save(frame..'.png',emu.takeScreenshot())
            save(frame..'.party',bytes(0xf000,1280))
            save(frame..'.palette',bytes(0,512,emu.memType.snesCgRam))
            save(frame..'.oam',bytes(0,544,emu.memType.snesSpriteRam))
            save(frame..'.vram',bytes(0,65536,emu.memType.snesVideoRam))
        end
        if frame==last then
            save('final.srm',bytes(0x306000,8192,emu.memType.snesMemory))
            entry('done',frame)
            finished=true
            emu.stop(0)
        end
    end,emu.eventType.endFrame)
end
