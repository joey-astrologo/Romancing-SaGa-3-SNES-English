-- Re-open inventory on 13 assisted bags. The leading three-row
-- Panacea panel must coexist with all eight quantities.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local keys={[7860]="select",[7980]="down",[8040]="down",[8100]="down"}
    local ids={3,17,106,147,167,172,194,64}
    local seeds,shots={},{}
    for page=0,12 do
        local start=8160+page*270
        seeds[start-30]=page
        keys[start],keys[start+150]="a","b"
        shots[start+120]=page
    end
    keys[11670]="b"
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
    hook(0xc5f4f7,function()
        if frame>=8130 then entry("line",emu.getState()["ppu.scanline"]) end
    end)
    emu.addEventCallback(function()
        frame=tick()
        if seeds[frame] then
            for i,id in ipairs(ids) do
                local n=1+(seeds[frame]*8+i-1)%99
                emu.write(0xf328+2*i,id,emu.memType.snesWorkRam)
                emu.write(0xf329+2*i,n,emu.memType.snesWorkRam)
            end
        end
        if frame>=8130 then
            entry("state",string.format("%04X %04X %04X %04X %04X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),read(0x6db),read(0x57b7)))
        end
        if shots[frame] then
            local file=assert(io.open(root..shots[frame]..".png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
            local counts={}
            for i=1,8 do counts[i]=read(0xf329+2*i) end
            entry("bag",table.concat(counts," "))
        end
        if frame==11940 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
