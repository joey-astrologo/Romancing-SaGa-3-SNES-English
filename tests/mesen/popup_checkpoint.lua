-- Cache the start of the second command sequence for isolated diagnostic runs.
return function(root,hook,read,word,frame)
    local saved=false
    local function checkpoint()
        if saved or frame()~=12400 then return end
        saved=true
        local file=assert(io.open(root.."12400.mss","wb"))
        file:write(emu.createSavestate())
        file:close()
    end
    hook(0x00FF07,checkpoint)
    hook(0xC1C1B8,checkpoint)
end
