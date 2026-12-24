-- Katarina starts with Masquerade. Change equipment and mastery only after
-- the first real selection. Each redraw uses the game's own cursor path.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local ram=emu.memType.snesWorkRam
    local function bytes(addr,count)
        local s={}
        for i=1,count do s[i]=string.char(read(addr+i-1))end
        return table.concat(s)
    end
    local function save(name,data)
        local f=assert(io.open(root..name,"wb"));f:write(data);f:close()
    end
    local keys={[7860]="select",[7980]="a",[8070]="a",[8190]="b"}
    local shots={[8160]="original"}
    local setups={}
    local function group(start,kind,page,ids,flags)
        local slots=kind=="gear" and 4 or 8
        keys[start]="a"
        setups[start-30]={kind=kind,ids=ids,flags=flags}
        for j=1,slots do
            if j>1 then keys[start+60*j]=kind=="gear" and page%2==1 and "up" or "down"end
            shots[start+30+60*j]=string.format("%s%02d-%d",kind,page,j)
        end
        keys[start+60*slots+60]="b"
    end
    local start=8280
    for line in io.lines(root.."../pages.txt") do
        local kind,k,ids,flags=line:match("^(%a+) (%d+) ([%d,]+) (%x+)$")
        if kind=="bag" and not keys[start] and k=="0" then
            keys[start]="b"
            for i=1,3 do keys[start+30+60*i]="down"end
            start=start+270
        end
        group(start,kind,tonumber(k),ids,flags)
        start=start+(kind=="gear" and 390 or 630)
    end
    local finish=start+30
    for _,pc in ipairs({0xc56a9b,0xc56aa6,0xc54957,0xc56bfb,0xc56c6a,0xc56c70,0xc56997})do
        hook(pc,function()
            local cpu=emu.getState()
            local d=cpu["cpu.d"]
            if pc==0xc56a9b or pc==0xc56aa6 then
                entry("item",string.format("%06X %d",pc,cpu["cpu.a"]&255))
            elseif pc==0xc54957 or pc==0xc56bfb then
                local k=read(d+0x1c)
                entry(pc==0xc54957 and "test" or "flag",
                      string.format("%d %d %d",k,read(0xf50a+(k>>3)),cpu["cpu.a"]&255))
            elseif pc==0xc56997 then
                entry("height",cpu["cpu.a"]&255)
            else
                entry(pc==0xc56c6a and "label" or "native",
                      string.format("%04X %d %d",word(d+0x75),word(d+6),word(d+10)))
            end
        end)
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
        local setup=setups[frame]
        if setup then
            local i=0
            for id in setup.ids:gmatch("%d+") do
                if setup.kind=="gear" then emu.write(0xf047+i,tonumber(id),ram)
                else
                    emu.write(0xf32a+2*i,tonumber(id),ram)
                    emu.write(0xf32b+2*i,i+1,ram)
                end
                i=i+1
            end
            i=0
            for value in setup.flags:gmatch("%x%x") do
                emu.write(0xf50a+i,tonumber(value,16),ram)
                i=i+1
            end
            entry("setup",setup.kind.." "..setup.ids.." "..setup.flags)
        end
        local key=shots[frame]
        if key then
            entry("screen",key)
            save(key..".png",emu.takeScreenshot())
            save(key..".state",bytes(0xf000,0x540)..bytes(0x914,2)..bytes(0x57ab,13))
        end
        if frame==finish then entry("done",frame);emu.stop(0)end
    end,emu.eventType.endFrame)
end
