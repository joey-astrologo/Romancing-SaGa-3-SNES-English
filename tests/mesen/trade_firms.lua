-- Reuse the Pidona entrance and inputs. Replace the grid ID for only one
-- load at a time. The original list drives the selected company's details.
return function(root,hook,entry,read,word,fail,tick)
local ram=emu.memType.snesWorkRam
local function put(k,v) emu.write(k,v,ram) end
local mode=assert(os.getenv('RS_FIRMS'))
local frame,seed,index,restore=0,nil,0,false
local count=tonumber(os.getenv('RS_COMPANY_COUNT') or '203')
if mode=='grid' then
    local addr,value
    hook(0xff07,function()
        if not seed and frame==1265 then seed=emu.createSavestate() end
        if restore then
            restore=false
            frame=1265
            emu.loadSavestate(seed)
        end
    end)
    hook(0xc4a409,function()
        local cell=emu.getState()['cpu.x']%256
        if not seed or cell>=9 then return fail("grid cursor") end
        addr=0xd20+cell
        value=read(addr)
        put(addr,9*index+cell<count and 9*index+cell or 255)
    end)
    hook(0xc4a40c,function()
        if not addr then return end
        put(addr,value)
        addr=nil
    end)
elseif mode=='wide' then
    local seeded=false
    hook(0xc47d90,function()
        if seeded then return end
        seeded=true
        put(0xfa94,read(0xfa94)-read(0xfa94)%16+5)
        for i=0,7 do put(0xf300+i,252) end
    end)
    hook(0xc4c3a1,function()put(0xcdce,1)end)
end
local function clock()
    if mode~='grid' or not seed then frame=tick() else
        frame=frame+1
        if frame==1350 then
            local f=assert(io.open(root..index..'.png','wb'))
            f:write(emu.takeScreenshot())
            f:close()
            index=index+1
            if index*9>=count then entry('done','grid') emu.stop(0) end
            restore=true
        end
    end
    return frame
end
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,clock)
end
