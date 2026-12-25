-- Observe the ordinary hero and Tatyana in the same two-member save.
return function(root,hook,entry,read,word,fail,tick)
    local frame,target=0,0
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
    local path=os.getenv('RS_BUSINESS'):gsub('hemlock_categories.lua','hemlock_aliases.lua')
    dofile(path)(root,hook,entry,read,word,fail,step,keys)
end
