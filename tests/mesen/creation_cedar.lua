-- Capture the keyboard, including the untouched eight-byte stock name.
return function(root,hook,entry,read,word,fail,tick)
    local function sample()
        local frame=tick()
        if frame==560 then
            local file=assert(io.open(root.."keyboard.png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
            file=assert(io.open(root.."keyboard.bin","wb"))
            file:write(string.char(read(0xF000),read(0x3D89)))
            for i=0,7 do file:write(string.char(read(0xF300+i))) end
            file:close()
        end
        return frame
    end
    dofile(os.getenv("RS_GROVE"))(root,hook,entry,read,word,fail,sample)
end
