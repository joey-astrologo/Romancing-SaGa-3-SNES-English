return function(root,hook,read,word,frame,entry)
    hook(0xC01B4C,function()
        if word(0x8D)==0x406 then
            local f=assert(io.open(root.."start.mss","wb"))
            f:write(emu.createSavestate())
            f:close()
            entry("fixture","406")
            emu.stop(0)
        end
    end)
    return function() end
end
