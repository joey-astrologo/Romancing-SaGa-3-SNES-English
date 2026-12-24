-- Isolated display limits. Borrow the six-person assisted selector,
-- supply level values after party setup, and set defense counters only
-- after the ordinary armor calculation. Whole party snapshots are paired.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    if root:find('/group/',1,true) or root:find('/switch/',1,true) then
        local std=os.getenv
        local path=std('RS_BUSINESS'):gsub('yew_defense.lua$','ash_digits.lua')
        os.getenv=function(k) if k=='RS_BUSINESS' then return path end return std(k) end
        local fields=assert(io.open(root..'levels.bin','wb'))
        local function snapshot()
            frame=tick()
            if frame>=9087 and frame<9690 then
                local data={}
                for _,i in ipairs({0x912a,0x9138,0x933a,0x93ba,0x943a,0x94ba,0x953a,0x95ba,0x963a}) do
                    for _,j in ipairs({0,64}) do
                        for k=0,3 do data[#data+1]=string.char(emu.read(i+j+k,emu.memType.snesVideoRam)) end
                    end
                end
                fields:write(table.concat(data))
            end
            if frame==9690 then fields:close() end
            return frame
        end
        dofile(path)(root,hook,entry,read,word,fail,snapshot)
        return
    end
    local pairs={{99,99},{0,9},{10,19},{88,8},{7,50},{98,42}}
    local levels={
        {0,9,10,49,50, 0,0,50,0,49,0},
        {11,22,33,44,50, 1,0,0,0,0,0},
        {50,40,30,20,10, 0,0,0,0,0,0},
        {99,88,77,66,55, 0,0,0,0,50,49},
        {100,255,10,8,0, 0,0,0,0,0,0},
        {0,1,2,3,4, 8,0,0,0,0,9}}
    local function put(pos,v) emu.write(pos,v,emu.memType.snesWorkRam) end
    hook(0x5DF8A0,function()
        if frame<7900 then return end
        local slot=read(0x6d7)
        local v=pairs[slot+1]
        put(0x3d42,v[1]) put(0x3d43,v[2])
        entry("defense",string.format("%d %d %d",slot,v[1],v[2]))
    end)
    local function sample()
        frame=tick()
        if frame==7802 then
            assert(read(0xf319)==6)
            for i,row in ipairs(levels) do
                for j,n in ipairs(row) do put(0xf024+(i-1)*128+j,n) end
            end
        end
        return frame
    end
    local script=os.getenv("RS_BUSINESS"):gsub("yew_defense.lua$","yew_equipment.lua")
    dofile(script)(root,hook,entry,read,word,fail,sample)
end
