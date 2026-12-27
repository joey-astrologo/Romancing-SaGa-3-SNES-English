-- Pidona acquisition. Only the matrix rewinds and replaces display operands.
return function(root,hook,entry,read,word,fail,tick)
local cases={}
for key in os.getenv('RS_ACTIONS'):gmatch('%d+') do
    cases[#cases+1]=tonumber(key)
end
local frame,seed,index,restore=0,nil,1,false
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
if #cases>0 then
    hook(0xff07,function()
        if not seed and frame==2090 then seed=emu.createSavestate() end
        if restore then
            restore=false
            frame=2090
            emu.loadSavestate(seed)
        end
    end)
    hook(0xc4474e,function()
        if not seed then return end
        local sp=emu.getState()['cpu.sp']
        if word(sp+1)~=0x1e then return fail('unexpected action') end
        if cases[index]<41 then put(sp+1,0x12) end
        put(0xb01,105)
        put(0xb02,2) -- parent 249, outside the first 203 labels
        -- Route the last three trials through the actual immunity checks.
        local k=cases[index]
        if k>=82 then
            put(sp+1,0x14)
            put(0xaaf8,k==84 and 2 or 0)
            put(0xa100,k==82 and 1 or 0)
            put(0xa108,k==83 and 1 or 0)
            put(0xa118,1)
            put(0xa110,4) -- Smear Campaign already pending
        end
        put(0xfa94,read(0xfa94)-read(0xfa94)%16+5)
        for i=0,7 do put(0xf300+i,252) end
    end)
end
hook(0xc44b90,function()
    if seed then put(0xa4f,cases[index]%41) end
    local ret=word(emu.getState()['cpu.sp']+1)
    entry('sentence',string.format('%d %04x %x',read(0xa4f),ret,word(0xabf)))
end)
local function clock()
    if not seed then frame=tick() else
        frame=frame+1
        if frame==2116 then
            local file=assert(io.open(root..'case-'..cases[index]..'.png','wb'))
            file:write(emu.takeScreenshot())
            file:close()
            if index==#cases then entry('done','matrix') emu.stop(0)
            else index=index+1 restore=true end
        end
    end
    -- Allow the new banner transfer to finish before comparing ink.
    if os.getenv('RS_PANEL')=='learned' and frame==2420 then
        local file=assert(io.open(root..'resisted.png','wb'))
        file:write(emu.takeScreenshot())
        file:close()
        entry('resisted',frame)
    end
    return frame
end
dofile(assert(os.getenv('RS_ACTION_SCRIPT')))(root,hook,entry,read,word,fail,clock)
end
