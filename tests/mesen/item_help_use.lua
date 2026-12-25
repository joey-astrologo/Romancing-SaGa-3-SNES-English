-- Two independent cold-boot fixtures. Set the field bag only before opening
-- the menu, or start Katarina's existing assisted Gwayne route.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local bedroom=os.getenv("RS_BEDROOM") and dofile(os.getenv("RS_BEDROOM"))
    -- A pending end-frame callback may arrive after the stop request.
    local finished=false
    local mode=tonumber(os.getenv("RS_CREATION"))
    local keys={[7860]="select",[7980]="down",[8040]="down",[8100]="down",[8160]="a",
        [8280]="a",[8370]="a",[8550]="down",[8640]="a",[8730]="a",
        [8910]="down",[9000]="a",[9090]="a",[9180]="b",[9300]="a",[9390]="a",[9480]="a",
        [9780]="up",[9870]="a",[9960]="b",[10050]="b",[10140]="b",[10290]="down"}
    local armed,battle
    local function write(addr,x)
        emu.write(addr,x,emu.memType.snesWorkRam)
        entry("setup",string.format("%04X %02X",addr,read(addr)))
    end
    local function save(name,data)
        local f=assert(io.open(root..name,"wb"))
        f:write(data)
        f:close()
    end
    local function seq(addr,n)
        local bytes={}
        for i=addr,addr+n-1 do bytes[#bytes+1]=string.char(read(i)) end
        return table.concat(bytes)
    end
    if mode==0 then
        for _,pc in ipairs({0xc56a9b,0xc573d6,0xc573d9,0xc573e4,0xc57447,0xc57450,
          0xc5745f,0xc574a5,0xc574bc,0xc569e5,0xc569eb,0xc56997,0xc57833,0xc578b4,0xc57501}) do
            hook(pc,function()
                local s=emu.getState()
                entry("call",string.format("%06X %04X %02X %02X %02X",pc,s["cpu.a"],read(0x6db),read(0x3d7f),read(0x57b7)))
            end)
        end
    else
        hook(0xc01b4c,function()
            if armed or word(0x8d)~=0x406 then return end
            write(0x8d,0xe6)
            write(0x8e,6)
            armed=true
        end)
        hook(0xc01bc6,function()
            if not armed or battle then return end
            local pc=read(0x7a)*65536+word(0x78)
            if emu.read(pc,emu.memType.snesMemory,false)~=0x19 then return end
            for _,g in ipairs({{0x16,231},{0x17,3},{0x20,1},
                 {0x47,mode==1 and 0 or 3},{0x48,mode==1 and 0 or 3},{0x49,255},{0x4a,255},
                 {0x4b,0x6a},{0x4c,0xaf},{0x4d,0xbb},{0x4e,0xff}})do write(0xf000+g[1],g[2]) end
            battle=frame
            entry("battle",string.format("%06X",pc))
        end)
    end
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif bedroom and bedroom[frame]~=nil then key=bedroom[frame]
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif mode==0 then
            if frame%30<4 then key=keys[frame-frame%30] end
        elseif frame>=7800 then
            if frame<7840 then key="up"
            elseif frame==7860 or frame==7861 or frame==8030 or frame==8031 or frame==8140 or frame==8141 then key="a"
            elseif not battle and frame>=8260 and (frame-8260)%180<2 then key="a"
            elseif battle then
                local t=frame-battle
                local nextSlot=mode==1 and 1080 or 1170
                if t>=nextSlot and t<nextSlot+4 then key="right"
                elseif t>=270 and t%90<4  then key=t>=360 and t<364 and "b" or "a" end
            end
        end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        if finished then return end
        frame=tick()
        if mode==0 then
            if frame==7800 then
                for j,id in ipairs({0,3,224,5}) do write(0xf328+2*j,id) write(0xf329+2*j,2) end
                write(0xf014,60)
                write(0xf01a,1)
            end
            if frame>=7800 then
                entry("state",string.format("%04X %04X %04X %04X %04X %04X %04X %04X %04X %02X %02X %02X %02X %02X",
                    word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),word(0xf014),word(0xf016),
                    word(0xf01a),word(0xf32e),read(0x6ab),read(0x57b7),read(0x3d7f),read(0x6db),read(0x6d7)))
            end
            if frame>=8100 and frame%30==0 then
                save(frame..".png",emu.takeScreenshot())
                save(frame..".bin",seq(0xf000,0x500))
            end
            if frame==10440 then finished=true entry("done",frame) emu.stop(0) end
        else
            if battle then
                local t=frame-battle
                if t<2050 then
                    local sample=string.format("%04X %04X %04X %04X %04X %04X %02X %02X %02X %02X",word(0x2014),word(0x2294),
                        word(0x2296),word(0xf014),word(0x914),word(0x99e),read(0xf047),read(0x22c7),read(0xf048),read(0x22c8))
                    entry("combat",sample)
                    if t%30==0 then save(t..".png",emu.takeScreenshot()) save(t..".bin",seq(0x2280,128)) end
                else finished=true entry("done",frame) emu.stop(0) end
            end
            if frame>=15300 then fail("No item encounter") end
        end
    end,emu.eventType.endFrame)
end
