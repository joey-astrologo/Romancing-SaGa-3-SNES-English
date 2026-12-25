-- One native 2-byte transfer already in the secondary queue when Skills opens.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function put(i,b) emu.write(i,b,emu.memType.snesWorkRam) end
    local function queue()
        return string.format('%04X %04X %04X %02X',word(0x3728),word(0x372a),word(0x372c),read(0x605))
    end
    hook(0x5da200,function()
        entry('queue',queue())
        if root:find('/busy/',1,true) then
            assert(read(0x3728)==0xff)
            for i=0,1 do put(0x372c+i,emu.read(0x7760+i,emu.memType.snesVideoRam)) end
            put(0x372a,2) put(0x372b,0) put(0x3728,0xb0) put(0x3729,0x3b)
            entry('occupied',queue())
        end
    end)
    for _,pc in ipairs({0x5da207,0x5da21d,0x5da217,0x5da240,0xc5f4e0}) do
        hook(pc,function() entry('flow',string.format('%06X ',pc)..queue()) end)
    end
    emu.addMemoryCallback(function(addr,val)
        if frame>=2750 then
            local s=emu.getState()
            entry('form',string.format('%06X %02X %02X%04X %04X %04X %04X %04X',addr,val,
                  s['cpu.k'],s['cpu.pc'],s['cpu.x'],s['cpu.y'],s['cpu.a'],s['cpu.sp']))
        end
    end,emu.callbackType.read,0xfd0000,0xfd013f,emu.cpuType.snes,emu.memType.snesMemory)
    local target=0
    local direct=root:find('/direct/',1,true)
    local keys=nil
    if direct then
        keys={[330]='a',[780]='select',[960]='down',[1050]='a',[1140]='a',
              [2130]='b',[2220]='b',[2310]='b'}
        for i=1,9 do keys[1140+90*i]='down' end
    end
    emu.addMemoryCallback(function(a,v)
        if a==0x2116 then target=v else target=(v*256+target)*2 end
    end,emu.callbackType.write,0x2116,0x2117,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(_,v)
        if frame<780 or frame>2400 or (v&1)==0 then return end
        local function b(a) return emu.read(a,emu.memType.snesMemory) end
        local function w(a) return b(a)+256*b(a+1) end
        if w(0x4300)==0x1801 then
            local s=emu.getState()
            entry("dma",string.format("%02X%04X %d %d %04X %02X%04X %04X",
                s["cpu.k"],s["cpu.pc"],s["ppu.scanline"],s["memoryManager.hClock"],
                target,b(0x4304),w(0x4302),w(0x4305)))
        end
    end,emu.callbackType.write,0x420b,0x420b,emu.cpuType.snes,emu.memType.snesMemory)
    local function step()
        frame=tick()
        if direct and frame>=1200 and frame<=2010 and (frame-1200)%90==0 then
            local out=assert(io.open(root..frame..'.row.png','wb'))
            out:write(emu.takeScreenshot()) out:close()
        end
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('redwood_queue.lua','hemlock_aliases.lua')
    dofile(path)(root,hook,entry,read,word,fail,step,keys)
end
