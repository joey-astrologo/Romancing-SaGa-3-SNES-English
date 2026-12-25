-- Controller-only visit to the formation list after loading the two-member save.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function info()
        local s=emu.getState()
        return string.format('%02X%04X %04X %04X %04X %04X %04X %04X %02X %d %d',
            s['cpu.k'],s['cpu.pc'],s['cpu.x'],s['cpu.y'],s['cpu.a'],s['cpu.sp'],
            word(s['cpu.sp']+1),word(s['cpu.sp']+3),read(0xf322),s['ppu.scanline'],s['memoryManager.hClock'])
    end
    emu.addMemoryCallback(function(addr,v)
        if frame>=900 then entry('read-form',string.format('%06X %02X ',addr,v)..info()) end
    end,emu.callbackType.read,0xfd0000,0xfd013f,emu.cpuType.snes,emu.memType.snesMemory)
    for _,pc in ipairs({0xfeaada,0xfeab44,0xfeb585}) do
        hook(pc,function() if frame>=900 then entry('call-form',info()) end end)
    end
    local function save(name,addr,n)
        local t={}
        for i=0,n-1 do t[#t+1]=string.char(read(addr+i)) end
        local f=assert(io.open(root..name,'wb'))
        f:write(table.concat(t)) f:close()
    end
    for _,pc in ipairs({0xc2e66e,0xc2e672,0xc2e701,0xc2e705,0xc2e71b,0xc2e71f,0xc2e77c,0xc2e780}) do
        hook(pc,function()
            local s=emu.getState()
            local dp=s['cpu.d']
            entry('staging',info()..string.format(' %04X %04X %04X %02X %04X %02X %04X %04X %02X',dp,
                word(dp+0x74),word(dp+0xaa),read(dp+0xac),word(dp+0x7e),read(dp+0x80),
                word(dp+0x66),word(0x9d8),read(dp+0x38)))
            save(string.format('%d-%06x.dp',frame,pc),dp,256)
            save(string.format('%d-%06x.bin',frame,pc),0x8200,4608)
        end)
    end
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',
                [1080]='down',[1140]='down',[1200]='a',[1320]='down',[1410]='a',
                [1560]='down',[1710]='up',[1860]='down',[2010]='b',[2160]='b',[2280]='b'}
    if root:find('/other/',1,true) then
        keys[1410]='down' keys[1500]='a'
    end
    local function step()
        frame=tick()
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('redwood_formation.lua','hemlock_aliases.lua')
    dofile(path)(root,hook,entry,read,word,fail,step,keys)
end
