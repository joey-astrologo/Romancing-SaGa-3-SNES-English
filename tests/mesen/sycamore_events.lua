-- Katarina opens the journal via the field command. The second case
-- substitutes a set of progress nibbles only while the list is assembled.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local many=tonumber(os.getenv("RS_CREATION"))==1
    local keys={[7860]='select',[7980]='down',[8040]='down',[8100]='down',[8160]='down',[8370]='a'}
    local last=many and 9840 or 9160
    if many then
        for i=1,13 do keys[8460+i*60]='down' end
        keys[9360]='up'
        keys[9480]='b'
        keys[9660]='b'
    else
        keys[8580]='right'
        keys[8700]='down'
        keys[8820]='a'
        keys[8940]='b'
    end
    local function save(name,data)
        local out=assert(io.open(root..name,"wb"))
        out:write(data) out:close()
    end
    local function bytes(addr,count,mem)
        local out={}
        for i=0,count-1 do out[i+1]=string.char(emu.read(addr+i,mem or emu.memType.snesWorkRam)) end
        return table.concat(out)
    end
    local prior={}
    hook(0xC57B41,function()
        save('progress.bin',bytes(0xf46a,128))
        if many then
            local flags={[0x81]=2,[0x80]=1,[0x53]=1,[0xb7]=6,[0x86]=1,[0x88]=3,
                         [0x97]=4,[0x9d]=1,[0x52]=1,[0x51]=1,[0xce]=1,[0xdc]=1,
                         [0x50]=1,[0x8c]=1,[0xfd]=1,[0x38]=1,[0x85]=4,[0x54]=1}
            for k,v in pairs(flags) do
                local p=0xf46a+k//2
                prior[p]=prior[p] or read(p)
                local shift=(1-k%2)*4
                emu.write(p,(read(p)&(~(15<<shift)))|(v<<shift),emu.memType.snesWorkRam)
            end
        end
        save('input.bin',bytes(0xf46a,128))
    end)
    hook(0xC57BB7,function()
        for p,v in pairs(prior) do emu.write(p,v,emu.memType.snesWorkRam) end
        prior={}
        entry("list",string.format("%d %d",read(0x606),read(0x3d84)))
        save("rows.bin",bytes(0x4f04,2*read(0x3d84)))
    end)
    hook(0xC57C40,function()
        entry("number",string.format("%d %d %d %d",read(0x606),read(0x608),read(0x60c),word(0x60e)))
    end)
    local function visit(addr,v)
        local s=emu.getState()
        entry("read",string.format("%06X %02X %04X",addr,v,s["cpu.pc"]))
    end
    for _,range in ipairs({{0xFDFDB5,0xFDFDC2},{0xFDFFE2,0xFDFFFF}}) do
        emu.addMemoryCallback(visit,emu.callbackType.read,range[1],range[2],emu.cpuType.snes,emu.memType.snesMemory)
    end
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
        if frame>=7830 then
            entry("state",string.format("%04X %04X %04X %04X",word(0x914),word(0xd9aa),word(0xd9ac),word(0xf31a)))
        end
        if frame>=8340 and frame%60==0 then
            save(frame..'.png',emu.takeScreenshot())
            save(frame..'.bin',bytes(0xf000,1280))
        end
        if frame==8520 or (many and (frame==8760 or frame==9240)) then
            save(frame..'.vram',bytes(0,65536,emu.memType.snesVideoRam))
        end
        if frame>=last then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
