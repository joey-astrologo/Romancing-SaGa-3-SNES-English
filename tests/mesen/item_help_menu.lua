-- Native item help and weapon-skill calls. The original item_stats sweep seeds
-- bag stacks only. Gear and this observer never write gameplay state.
return function(root,hook,entry,read,word,fail,tick)
    local function bytes(addr,count)
        local data={}
        for i=addr,addr+count-1 do data[#data+1]=string.char(read(i)) end
        return table.concat(data)
    end
    local function save(key,data)
        local f=assert(io.open(root..key,"wb"))
        f:write(data)
        f:close()
    end
    for _,pc in ipairs({0xC56A9B,0xC56AA6,0xC56C6A,0xC56C70,0xC5DDA0,0xC5DDA3,0xC56997,0xC569E5}) do
        hook(pc,function()
            local s=emu.getState()
            local dp=s["cpu.d"]
            entry("item",string.format("%06X %02X%04X %02X %04X %04X %04X %04X %02X %02X",pc,
                read(dp+0x77),word(dp+0x75),read(dp+6),word(dp+10),s["cpu.a"],s["cpu.x"],s["cpu.y"],read(dp+8),read(0x57b7)))
        end)
    end
    local function observe(key)
        save(key..".state",bytes(0xf000,0x500)..bytes(0x914,2)..bytes(0x57ab,13))
    end
    local function logged(key,value)
        if key=="screen" then observe(value) end
        entry(key,value)
    end
    local mode=tonumber(os.getenv("RS_CREATION"))
    if mode<=1 then
        local driver=mode==1 and "gear_labels.lua" or "item_stats.lua"
        dofile((assert(os.getenv("RS_DRIVER")):gsub("creation_labels.lua$",driver)))(root,hook,logged,read,word,fail,tick)
        return
    end
    local frame=0
    local keys={[7860]="select",[7980]="a",[8070]="a",[8190]="down",[8250]="down",[8310]="down",
                [8370]="b",[8460]="b",[8550]="down",[8610]="down",[8670]="down",[8730]="a"}
    local shots={[8160]="equipped",[8220]="greatsword",[8280]="balm",[8340]="stone"}
    local seeds={}
    local weapons={11,12,13,15,18,22,29,36,37,45,46,52,76,77,8,20}
    local function identify(page,i)
        if page>=5 then return weapons[8*(page-5)+i+1] end
        return page==0 and i or (216+page*8+i)%255
    end
    for page=0,6 do
        local first=8730+690*page
        if page>0 then keys[first-90]="b" keys[first]="a" end
        seeds[first-30]=page
        for i=0,7 do
            if i>0 then keys[first+60*i+60]="down" end
            shots[first+90+i*60]=string.format("case%03d",8*page+i)
        end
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
        local page=seeds[frame]
        if page then
            for i=0,7 do
                local id=identify(page,i)
                emu.write(0xf32a+i*2,id,emu.memType.snesWorkRam)
                emu.write(0xf32b+i*2,i+1,emu.memType.snesWorkRam)
                entry("stack",string.format("%02X %d",id,i+1))
            end
        end
        if shots[frame] then
            local key=shots[frame]
            logged("screen",key)
            save(key..".png",emu.takeScreenshot())
        end
        if frame==13390 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
