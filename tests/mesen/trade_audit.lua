-- Record every fallback into the Japanese text painter and check which
-- of the preloaded auction tilemaps the original CPU actually selects.
return function(root,hook,entry,read,word,fail,tick)
hook(0xc439ff,function()
    local s=emu.getState()
    local x=s['cpu.x']
    if x>=256 then
        entry('native',string.format('%02X%04X %d %04X %04X',x%256,s['cpu.a'],x//256,
            word(s['cpu.sp']+1),word(s['cpu.sp']+3)))
    end
end)
for _,a in ipairs({0xc4738a,0xc473ac}) do
    hook(a,function()
        local s=emu.getState()
        if s['cpu.y']==0 then entry('template',string.format('%X %d',a,s['cpu.x'])) end
    end)
end
dofile(assert(os.getenv('RS_AUDIT_SCRIPT')))(root,hook,entry,read,word,fail,tick)
end
