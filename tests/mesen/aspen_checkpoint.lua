-- Save before the post-fight checks or before Julian's first encounter.
local function save(root,at,hook,tick)
    local saved=false
    hook(0x00FF07,function()
        if tick()==at and not saved then
            saved=true
            local f=assert(io.open(root.."start.mss","wb"))
            f:write(emu.createSavestate())
            f:close()
        end
    end)
end
if os.getenv("RS_OPENING") then
    local frame=0
    dofile(os.getenv("RS_OPENING"))
    save(os.getenv("RS_OUT").."/",9800,function(addr,fn)
        emu.addMemoryCallback(fn,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
    end,function()return frame end)
    emu.addEventCallback(function()frame=frame+1 end,emu.eventType.endFrame)
else
    return function(root,hook,read,word,frame,entry)
        save(root,11000,hook,frame)
        return dofile(os.getenv("RS_VICTORY"))(root,hook,read,word,frame,entry)
    end
end
