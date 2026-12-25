-- Katarina visits the armor picker. Only supply gear on named fixture routes.
return function(root,hook,entry,read,word,fail,tick)
    local getenv=os.getenv
    local path=getenv('RS_BUSINESS'):gsub('thyme_menu.lua$','chestnut_equipment.lua')
    os.getenv=function(k)
        if k=='RS_BUSINESS' then return path end
        return getenv(k)
    end
    local gear={
        swap={169,103}, -- Silk Shirt to Star Mail
        mixed={108,109}, -- Shucho to Byakko
        neutral={111,109} -- Koryu to Byakko
    }
    local mode=root:match('/(swap)/') or root:match('/(mixed)/') or root:match('/(neutral)/')
    local frame=0
    local function step()
        frame=tick()
        if mode and frame==7800 then
            assert(read(0xf000)==7 and read(0xf319)==1)
            assert(read(0xf04b)==169 and read(0xf32a)==144 and read(0xf32b)==1)
            emu.write(0xf04b,gear[mode][1],emu.memType.snesWorkRam)
            emu.write(0xf32a,gear[mode][2],emu.memType.snesWorkRam)
        end
        if (frame>=8494 and frame<=8505)or(frame>=8579 and frame<=8588)or(frame>=8669 and frame<=8685)then
            local dump={}
            for n=1,65536 do dump[n]=string.char(emu.read(n-1,emu.memType.snesVideoRam)) end
            local file=assert(io.open(root..frame..'.vram','wb'))
            file:write(table.concat(dump))
            file:close()
        end
        if (frame>=8544 and frame<=8556)or(frame>=8634 and frame<=8646)then
            local file=assert(io.open(root..frame..'.png','wb'))
            file:write(emu.takeScreenshot())
            file:close()
        end
        return frame
    end
    for _,pc in ipairs({0xc568f4,0xc568f9,0xc56918,0xc5691d,0xc5696c})do
        hook(pc,function()
            local s=emu.getState()
            entry('delta',string.format('%06X %04X %04X %04X %04X %04X %04X %04X %04X %d %d',
               pc,s['cpu.x'],s['cpu.y'],word(0x640),word(0x642),word(0x644),word(0x610),word(0x60a),
               s['cpu.sp'],s['ppu.scanline'],s['memoryManager.hClock']))
        end)
    end
    dofile(path)(root,hook,entry,read,word,fail,step)
    if mode=='swap' then
        emu.addEventCallback(function()
            if frame>=8580 and frame<8584 then emu.setInput({up=false},0) end
        end,emu.eventType.inputPolled)
    end
    os.getenv=getenv
end
