return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local limits=root:find('/limits/',1,true)
    local weapon=root:find('/weapon/',1,true)
    local shoulder=root:find('/shoulder/',1,true)
    local function put(pos,v) emu.write(pos,v,emu.memType.snesWorkRam) end
    if limits then
        -- Change the display arguments, never equipment or its calculation.
        for _,q in ipairs({{0xc568ea,0x641,99},{0xc5690e,0x643,10}}) do
            local original
            hook(q[1],function() original=read(q[2]) put(q[2],q[3]) end)
            hook(q[1]+2,function() put(q[2],original) end)
        end
        hook(0xc5cba8,function()
            if frame<8070 or word(0x60a)~=0x5400 then return end
            local x,y=read(0x606),read(0x608)
            if x==8 then put(0x60e,y==22 and 98 or 77)
            elseif x==22 then put(0x60e,y==21 and 99 or 10)
            elseif x==29 then put(0x60e,y==3 and 10 or 99) end
        end)
    end
    for _,pc in ipairs({0xc53411,0xc5cba8,0xc5d818,0xc5593c,0xc55c10,0xc56989,0xc5f959,0xc53d1c,0xc569e5,0xc53d36,0xc5f4af,0xc56714}) do
        hook(pc,function()
            if frame<7875 then return end
            local s=emu.getState()
            entry("draw",string.format("%06X %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %d %d",pc,word(s['cpu.sp']+1),word(0x606),word(0x608),word(0x60a),word(0x60c),word(0x60e),word(0x610),word(0x2b24),word(0x2b26),word(0x3728),word(0x372a),word(0x3d41),s["ppu.scanline"],s["memoryManager.hClock"]))
        end)
    end
    local function save(name,data)
        local f=assert(io.open(root..frame..name,"wb"))
        f:write(data) f:close()
    end
    local function observe()
        frame=tick()
        if shoulder and frame==7800 then
            -- Display fixture only. Clone the already active hero, then use
            -- the stock class, identity and loadout for each extra row.
            assert(read(0xf000)==7 and read(0xf319)==1)
            for i,id in ipairs({0,1,2,4,5}) do
                local base=0xf000+128*i
                for j=0,127 do put(base+j,read(0xf000+j)) end
                local function stat(j)
                    return emu.read(0xfe0600+48*id+j,emu.memType.snesMemory)
                end
                put(base,id) put(base+1,stat(0)) put(base+2,stat(1)) put(base+3,stat(2))
                for j=0,7 do put(base+0x47+j,stat(31+j)) end
            end
            put(0xf319,6)
        end
        if shoulder and frame>=8028 and frame<=8052 or frame>=7950 and frame%30~=0 and (frame%30>=28 or frame%30<=2) then
            save(".png",emu.takeScreenshot())
        end
        if shoulder and frame>=8130 and frame<8610 and (frame-8130)%60<=24 or frame>=8068 and frame<=8094 or frame>=8789 and frame<=8820 then
            local data={}
            for i=0,65535 do data[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            local f=assert(io.open(root..frame..".vram","wb"))
            f:write(table.concat(data)) f:close()
        end
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('chestnut_equipment.lua','yew_equipment.lua')
    dofile(path)(root,hook,entry,read,word,fail,observe)
    if weapon or limits or shoulder then
        emu.addEventCallback(function()
            if frame%30>=4 then return end
            if shoulder and frame>=8130 and frame<8790 then
                local n=(frame-8130)//60
                local press=(frame-8130)%60<4 and n<8
                emu.setInput({a=false,down=false,up=false,l=press and n==6,r=press and n~=6},0)
            elseif weapon and frame>=8250 and frame<8790 then
                emu.setInput({a=false,down=false,up=false},0)
            elseif limits and frame>=8670 and frame<8674 then
                emu.setInput({a=false,b=true},0)
            end
        end,emu.eventType.inputPolled)
    end
end
