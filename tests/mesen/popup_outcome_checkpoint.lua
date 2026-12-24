-- Save two private checkpoints before skill selection. The diagnostics never
-- restore into the original power-on process.
return function(root,hook,read,word,frame)
    local saved={}
    hook(0x00FF07,function()
        local t=frame()
        if saved[t] or (t~=10600 and t~=12400) then return end
        saved[t]=true
        local f=assert(io.open(root..t..".mss","wb"))
        f:write(emu.createSavestate())
        f:close()
    end)
end
