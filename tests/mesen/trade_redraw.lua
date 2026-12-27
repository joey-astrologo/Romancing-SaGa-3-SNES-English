-- The screenshot callback can see the last or next display during fades.
-- Compare the actual PPU memories on the sample tick and around the results redraw.
return function(root,hook,entry,read,word,fail,tick)
local raid=os.getenv('RS_PANEL')=='raid'
local function dump(mem,n)
    local bytes={}
    for a=0,n-1 do bytes[a+1]=string.char(emu.read(a,mem)) end
    return table.concat(bytes)
end
local function sample()
    local n=tick()
    if (n>=(raid and 1920 or 1260) and n%60==0) or (raid and n>=2997 and n<=3003) then
        local out=assert(io.open(root..n..'.bin','wb'))
        out:write(dump(emu.memType.snesSpriteRam,544),dump(emu.memType.snesCgRam,512),
                  dump(emu.memType.snesVideoRam,65536))
        out:close()
    end
    return n
end
dofile(assert(os.getenv('RS_SETUP')))(root,hook,entry,read,word,fail,sample)
end
