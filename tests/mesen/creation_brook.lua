-- Keep the tracked roster route and capture the state just before accepting the gender.
return function(root,hook,entry,read,word,fail,tick)
    local function sample()
        local frame=tick()
        if frame==325 then
            local file=assert(io.open(root.."choice.png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
        end
        return frame
    end
    dofile(os.getenv("RS_ROSTER"))(root,hook,entry,read,word,fail,sample)
end
